
"""Define the LangChain tools used by the e-bike chatbot.

Provides catalogue search, product details, live stock checks,
order verification, workshop selection and repair cost estimation.
"""

from langchain.tools import tool
from src.data_loader import load_json
import csv
from math import radians, sin, cos, asin, sqrt


@tool
def inventory_search(
    max_price_eur: float | None = None,
    category: str | None = None
) -> list[dict]:
    """Search the e-bike catalogue by budget and optional category.

    Args:
        max_price_eur: Customer's original budget in EUR.
            The tool automatically applies a 5% margin.
            If None, no price limit is applied.
        category: Optional bike category from the catalogue.
            If None, search across all categories.
            Use only when the customer requests a specific category.
    """
    bikes = load_json("bikes.json")
    results = []

    # Apply the 5% margin to the customer's budget
    price_limit = (
        max_price_eur * 1.05
        if max_price_eur is not None
        else None
    )

    for bike in bikes:

        # Exclude discontinued bikes
        if bike["status"] != "active":
            continue

        # Filter by category when specified
        if category is not None:
            if bike["category"].casefold() != category.casefold():
                continue

        # Normalize prices
        price = float(
            str(bike["price_eur"])
            .replace(" ", "")
            .replace(",", ".")
        )

        # Filter by budget, including the 5% margin
        if price_limit is not None and price > price_limit:
            continue

        # Return only the information needed for selection
        results.append({
            "sku": bike["sku"],
            "model": bike["model"],
            "category": bike["category"],
            "tags": (
                bike["tags"].split(",")
                if isinstance(bike["tags"], str)
                else bike["tags"]
            ),
            "price_eur": price
        })

    # Prioritize Aurora X1 for budgets above EUR 3000
    if max_price_eur is not None and max_price_eur > 3000:
        results.sort(
            key=lambda bike: (
                bike["model"] != "Aurora X1",
                bike["price_eur"]
            )
        )
    else:
        results.sort(key=lambda bike: bike["price_eur"])

    return results

@tool
def product_detail(skus: list[str]) -> list[dict]:
    """Retrieve detailed specifications for one or more e-bikes.

    Use this tool after inventory_search to compare bike
    specifications before making a recommendation.

    Args:
        skus: List of exact bike identifiers returned by
            inventory_search.
            Example: ["EB-URB-01", "EB-URB-02"].
            Do not invent or modify SKU values.
    """
    bikes = load_json("bikes.json")

    bikes_by_sku = {
        bike["sku"]: bike
        for bike in bikes
    }

    results = []

    for sku in skus:
        bike = bikes_by_sku.get(sku)

        if bike is not None:
            results.append(bike)
        else:
            results.append({
                "sku": sku,
                "error": "Bike not found"
            })

    return results


@tool
def stock_live_check(sku: str, country: str) -> dict:
    """Check current stock and delivery information for a bike.

    Use this tool before recommending a bike to a customer.
    It combines live stock quantities with delivery information
    from the nightly snapshot.

    Args:
        sku: Exact bike SKU returned by inventory_search.
            Example: "EB-URB-02".
        country: Two-letter destination country code.
            Accepted values: BE, NL, LU, FR, DE.
    """

    sku = sku.strip()
    country = country.strip().upper()

    if country not in {"BE", "NL", "LU", "FR", "DE"}:
        return {"error": "Unsupported country", "available": False}

    # Load both stock files
    live = load_json("stock_live.json")
    snapshot = load_json("stock_snapshot_nightly.json")

    # Find current stock for the requested bike and country
    live_data = next(
        (
            item for item in live
            if item["sku"] == sku
            and item["country"] == country
        ),
        None
    )

    # Find shipping information in the nightly snapshot
    snapshot_data = next(
        (
            item for item in snapshot
            if item["sku"] == sku
            and item["country"] == country
        ),
        None
    )

    if live_data is None or snapshot_data is None:
        return {
            "sku": sku,
            "country": country,
            "available": False,
            "error": "Stock or delivery information unavailable"
        }

    stock = live_data["stock_live"]
    ships = snapshot_data["ships_to_country"]

    return {
        "sku": sku,
        "country": country,
        "stock_live": stock,
        "ships_to_country": ships,
        "lead_time_days": snapshot_data["lead_time_days"],
        "available": stock > 0 and ships
    }


@tool
def order_lookup(order_id: str, postal_code: str) -> dict:
    """Look up a customer order after verifying its identity.

    Use this tool for after-sales support, warranty claims
    and repair requests.

    Both the order number and the postal code are required.
    Never disclose order information before both match.

    Args:
        order_id: The customer's order number.
        postal_code: Postal code associated with the order.
    """
    orders = load_json("orders.json")

    for order in orders:
        if (
            str(order["order_id"]).strip() == str(order_id).strip()
            and str(order["postal_code"]).strip() == str(postal_code).strip()
        ):
            return {
                "found": True,
                "order": order
            }

    return {
        "found": False,
        "order": None,
        "error": "Order not found or identity verification failed."
    }

def normalize_list(value):
    """Convert a list or comma-separated string into a list."""

    if isinstance(value, list):
        return [str(item).strip() for item in value]

    if isinstance(value, str):
        return [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]

    return []



@tool
def workshop_search(
    country: str,
    postal_code: str,
    motor_brand: str,
    warranty_required: bool = False
) -> list[dict]:
    """Find compatible workshops for e-bike inspections and repairs.

    Use this tool when a customer asks where or how to get
    their bike inspected or repaired.
    Call it directly when the required information is available.
    Do not ask for permission to search or request information
    already obtained from the verified order.
    For dealer purchases, refer the customer to the selling
    dealer instead.

    Args:
        country: Customer country code (BE, NL, LU, FR, DE),
            obtained from order_lookup.
        postal_code: Customer postal code used to calculate
            distances, obtained from order_lookup.
        motor_brand: Motor brand obtained from product_detail.
        warranty_required: True for covered warranty repairs.
            Returns only authorised warranty partners
            offering warranty_work.
            False for non-warranty repairs.
            Returns all compatible workshops.

    Returns:
        Open workshops certified for the motor brand,
        with complete data and distance_km,
        sorted by geographical distance.

    Check services and notes before recommending a workshop,
    especially for cargo bikes and speed pedelecs.
    """

    workshops = load_json("workshops.json")

    country = country.strip().upper()
    postal_code = str(postal_code).strip()
    motor_brand = motor_brand.strip().casefold()

    # 1. Retrieve customer coordinates
    customer_location = None

    with open(
        "data/geo_postcodes.csv",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        for row in csv.DictReader(file):

            if (
                row["country"].strip().upper() == country
                and row["postal_code"].strip() == postal_code
            ):
                customer_location = (
                    float(row["lat"]),
                    float(row["lon"])
                )
                break

    if customer_location is None:
        return []

    # 2. Filter compatible workshops
    results = []

    for workshop in workshops:

        # Same country
        if str(workshop.get("country", "")).strip().upper() != country:
            continue

        # Open workshop
        if str(workshop.get("status", "")).strip().lower() != "open":
            continue

        # Certified motor brands
        brands = normalize_list(
            workshop.get("certified_motor_brands")
        )

        if motor_brand not in [
            brand.casefold() for brand in brands
        ]:
            continue

        # Warranty authorisation
        if warranty_required:

            if workshop.get("authorised_warranty_partner") is not True:
                continue

            services = normalize_list(
                workshop.get("services")
            )

            if "warranty_work" not in [
                service.casefold() for service in services
            ]:
                continue

        # 3. Calculate geographical distance
        lat1, lon1 = map(radians, customer_location)
        lat2 = radians(float(workshop["lat"]))
        lon2 = radians(float(workshop["lon"]))

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            sin(dlat / 2) ** 2
            + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        )

        distance_km = 6371 * 2 * asin(
            sqrt(min(1.0, a))
        )

        # 4. Return full workshop data
        result = workshop.copy()
        result["distance_km"] = round(distance_km, 1)

        results.append(result)

    # 5. Sort by geographical distance
    results.sort(
        key=lambda workshop: workshop["distance_km"]
    )

    return results

@tool
def repair_cost_lookup(
    motor_brand: str,
    labour_rate_eur_h: float
) -> list[dict]:
    """Find compatible repairs and calculate their estimated costs.

    Use this tool when a customer requests a repair cost
    estimate or when a repair cost is needed to assess
    the EUR 250 warranty escalation threshold.

    Call it after workshop_search, once a compatible
    workshop and its hourly labour rate are known.

    Args:
        motor_brand: Motor brand from product_detail.
            Include rows matching this brand or "any".
        labour_rate_eur_h: Hourly labour rate in EUR
            from the selected workshop.

    Returns:
        Compatible repair entries with their original data,
        total_cost_eur and exceeds_escalation_threshold.

    The EUR 250 threshold applies to the retailer's cost
    of a warranty repair, not automatically to every
    customer-facing workshop estimate.
    """

    motor_brand = motor_brand.strip().casefold()

    if labour_rate_eur_h < 0:
        return []

    results = []

    with open(
        "data/repair_costs.csv",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        for row in csv.DictReader(file):

            row_brand = str(
                row.get("motor_brand", "")
            ).strip().casefold()

            if row_brand not in (motor_brand, "any"):
                continue

            part_cost = float(row["part_cost_eur"])
            labour_hours = float(row["labour_hours"])

            total_cost = round(
                part_cost + labour_hours * labour_rate_eur_h,
                2
            )

            result = row.copy()

            result["total_cost_eur"] = total_cost

            result["exceeds_escalation_threshold"] = (
                total_cost > 250
            )

            results.append(result)

    return results
