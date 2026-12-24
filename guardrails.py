def is_diet_allowed(user_diet, dish):

    if user_diet == "veg":
        return dish.veg_type == "veg"

    if user_diet == "jain":
        return dish.veg_type == "veg" and dish.jain_friendly

    if user_diet == "eggetarian":
        return dish.veg_type in ["veg", "egg"]

    if user_diet == "nonveg":
        return dish.veg_type in ["veg", "egg", "nonveg"]

    return False


def is_allergen_safe(user_allergens, dish):

    user_allergens = {
        allergen.strip().lower()
        for allergen in user_allergens
    }

    dish_allergens = {
        allergen.strip().lower()
        for allergen in dish.allergens
    }

    return user_allergens.isdisjoint(dish_allergens)


def is_dish_safe(user, dish):

    if not is_diet_allowed(user.diet, dish):
        return False

    if not is_allergen_safe(user.allergens, dish):
        return False

    return True