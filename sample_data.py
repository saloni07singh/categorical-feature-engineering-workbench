
import csv
import io
import random


def generate_sample_csv():
    """
    Generate a reproducible sample retail dataset.
    """

    random_generator = random.Random(42)

    regions = [
        "North",
        "South",
        "East",
        "West",
        "Central"
    ]

    categories = [
        "Electronics",
        "Clothing",
        "Furniture",
        "Groceries",
        "Accessories"
    ]

    output = io.StringIO()

    fieldnames = [
        "order_id",
        "region",
        "product_category",
        "return_status"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for index in range(1, 501):

        region = random_generator.choice(regions)
        category = random_generator.choice(categories)

        # Different return probabilities by region
        probabilities = {
            "North": 0.20,
            "South": 0.25,
            "East": 0.15,
            "West": 0.40,
            "Central": 0.30
        }

        is_returned = (
            random_generator.random()
            < probabilities[region]
        )

        status = (
            "Returned"
            if is_returned
            else "Not Returned"
        )

        writer.writerow({
            "order_id": f"ORD{index:04d}",
            "region": region,
            "product_category": category,
            "return_status": status
        })

    output.seek(0)

    return output
