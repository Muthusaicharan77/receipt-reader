"""
Category configuration for item categorization.
Each category has a list of keywords that help identify items belonging to that category.
"""

CATEGORY_KEYWORDS = {
    "Chocolates": [
        "schokolade", "schoko", "chocolate", "mars", "snickers", "twix", "milka",
        "kinder", "ferrero", "ritter", "lindt", "toblerone", "bounty", "kitkat",
        "nutella", "praline", "truffle"
    ],
    "Milk & Dairy": [
        "milch", "milk", "käse", "cheese", "butter", "joghurt", "yogurt", "sahne",
        "cream", "quark", "frischkäse", "mozzarella", "gouda", "emmentaler",
        "parmesan", "buttermilch", "molke", "dairy"
    ],
    "Chips & Snacks": [
        "chips", "flips", "nachos", "cracker", "salzstangen", "pretzel", "popcorn",
        "erdnüsse", "peanuts", "nüsse", "nuts", "pistazien", "cashew", "mandeln",
        "snack", "knabber", "crisps", "doritos", "pringles", "lays"
    ],
    "Beverages": [
        "wasser", "water", "saft", "juice", "cola", "pepsi", "fanta", "sprite",
        "limo", "limonade", "bier", "beer", "wein", "wine", "kaffee", "coffee",
        "tee", "tea", "energy", "red bull", "monster", "getränk", "drink",
        "mineral", "sprudel", "smoothie", "shake"
    ],
    "Bread & Bakery": [
        "brot", "bread", "brötchen", "roll", "baguette", "toast", "kuchen", "cake",
        "torte", "gebäck", "pastry", "croissant", "donut", "muffin", "bagel",
        "ciabatta", "vollkorn", "weizen", "roggen"
    ],
    "Fruits & Vegetables": [
        "apfel", "apple", "banane", "banana", "orange", "tomate", "tomato",
        "gurke", "cucumber", "salat", "lettuce", "karotte", "carrot", "kartoffel",
        "potato", "zwiebel", "onion", "paprika", "pepper", "obst", "fruit",
        "gemüse", "vegetable", "beere", "berry", "erdbeere", "strawberry"
    ],
    "Meat & Fish": [
        "fleisch", "meat", "wurst", "sausage", "schinken", "ham", "hähnchen",
        "chicken", "rind", "beef", "schwein", "pork", "fisch", "fish", "lachs",
        "salmon", "thunfisch", "tuna", "salami", "bratwurst", "steak"
    ],
    "Frozen Foods": [
        "tiefkühl", "frozen", "eis", "ice cream", "pizza", "tk", "gefror"
    ],
    "Pasta & Rice": [
        "nudeln", "pasta", "spaghetti", "penne", "fusilli", "reis", "rice",
        "tagliatelle", "lasagne", "ravioli", "tortellini"
    ],
    "Condiments & Sauces": [
        "soße", "sauce", "ketchup", "mayo", "mayonnaise", "senf", "mustard",
        "essig", "vinegar", "öl", "oil", "olivenöl", "olive oil", "gewürz",
        "spice", "salz", "salt", "pfeffer", "pepper", "zucker", "sugar"
    ],
    "Cereals & Breakfast": [
        "müsli", "cereal", "cornflakes", "haferflocken", "oats", "granola",
        "frühstück", "breakfast", "marmelade", "jam", "honig", "honey"
    ],
    "Household Items": [
        "spülmittel", "dish soap", "waschmittel", "detergent", "toilettenpapier",
        "toilet paper", "küchentücher", "paper towel", "seife", "soap",
        "zahnpasta", "toothpaste", "müllbeutel", "trash bag",
        "reiniger", "cleaner", "schwamm", "sponge"
    ],
    "Personal Care": [
        "shampoo", "creme", "cream", "lotion", "deo", "deodorant", "parfum", "perfume",
        "rasierer", "razor", "kosmetik", "cosmetics", "makeup", "lippenstift",
        "lipstick", "mascara", "duschgel", "shower gel"
    ],
    "Alcohol": [
        "bier", "beer", "wein", "wine", "schnaps", "vodka", "whisky", "rum",
        "gin", "sekt", "champagne", "alkohol", "alcohol"
    ],
    "Baby Products": [
        "baby", "windel", "diaper", "babynahrung", "baby food", "schnuller",
        "pacifier", "flasche", "bottle"
    ],
    "Pet Supplies": [
        "hund", "dog", "katze", "cat", "tierfutter", "pet food", "leckerli",
        "treats", "katzenstreu", "cat litter"
    ],
    "Other": []  # Catch-all category
}

# Priority order for categorization (some items might match multiple categories)
CATEGORY_PRIORITY = [
    "Chocolates",
    "Milk & Dairy",
    "Chips & Snacks",
    "Alcohol",  # Before Beverages to catch beer/wine specifically
    "Beverages",
    "Bread & Bakery",
    "Fruits & Vegetables",
    "Meat & Fish",
    "Frozen Foods",
    "Pasta & Rice",
    "Condiments & Sauces",
    "Cereals & Breakfast",
    "Baby Products",
    "Pet Supplies",
    "Personal Care",  # Before Household Items to catch shampoo
    "Household Items",
    "Other"
]
