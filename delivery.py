import math


def calculate_distance(lat1, lng1, lat2, lng2):

    radius = 6371

    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlng / 2) ** 2
    )

    c = 2 * math.asin(math.sqrt(min(1, a)))

    return radius * c

def calculate_eta(user, restaurant, dish):

    distance = calculate_distance(
        user.lat,
        user.lng,
        restaurant.lat,
        restaurant.lng
    )

    travel_minutes = math.ceil((distance / 20) * 60)

    eta = dish.prep_minutes + travel_minutes

    return eta