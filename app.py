"""
app.py
─────────────────────────────────────────────
Restaurant Recommender System — Interactive CLI

Run: python app.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "core"))
from cf_engine import RestaurantCF

# Colour codes for terminal
R = "\033[91m"   # red
G = "\033[92m"   # green
Y = "\033[93m"   # yellow
B = "\033[94m"   # blue
C = "\033[96m"   # cyan
W = "\033[97m"   # white
D = "\033[2m"    # dim
X = "\033[0m"    # reset
BOLD = "\033[1m"

LINE  = f"{D}{'─'*62}{X}"
DLINE = f"{BOLD}{'═'*62}{X}"

cf = RestaurantCF()


def cls():
    print("\n" * 2)


def header():
    print(DLINE)
    print(f"{BOLD}{C}  🍽️  RESTAURANT RECOMMENDER SYSTEM{X}")
    print(f"{D}     Powered by Collaborative Filtering  |  50 Restaurants{X}")
    print(DLINE)


def show_restaurant(r: dict, index: int = None, show_reason: bool = False):
    prefix = f"  {Y}{index}.{X}" if index else "  "
    stars  = f"{G}{'★' * round(r['predicted_rating'])}{'☆' * (5 - round(r['predicted_rating']))}{X}"
    cross  = f"  {C}[Try something new!]{X}" if r.get("is_cross_cuisine") else ""
    print(f"{prefix} {BOLD}{r['name']}{X}  {D}({r['cuisine']} · {r['city']} · ₹{r['price']}/person){X}")
    print(f"       {stars} {Y}{r['predicted_rating']}/5.0{X}{cross}")
    if show_reason:
        print(f"       {D}💡 {r['reason']}{X}")
    print(f"       {D}Tags: {', '.join(r['tags'])}{X}")
    print()


def rate_restaurant_flow(username: str):
    """Flow: browse restaurants → pick one → rate it."""
    print(f"\n{LINE}")
    print(f"{BOLD}  📍 Rate a Restaurant You Visited{X}")
    print(LINE)
    print(f"  {D}Type a keyword to search (name / cuisine / city) or press Enter to browse all:{X}")

    query = input(f"  {C}Search:{X} ").strip().lower()

    # Filter restaurants
    all_rests = cf.get_all_restaurants()
    if query:
        all_rests = [r for r in all_rests if
                     query in r["name"].lower() or
                     query in r["cuisine"].lower() or
                     query in r["city"].lower() or
                     any(query in t for t in r["tags"])]

    if not all_rests:
        print(f"  {R}No restaurants found for '{query}'.{X}")
        return

    # Show list
    print(f"\n  {BOLD}{'#':<5} {'Name':<28} {'Cuisine':<18} {'City':<15} {'₹/person'}{X}")
    print(f"  {D}{'─'*70}{X}")
    for i, r in enumerate(all_rests[:30], 1):
        cr = r.get("community_rating")
        cr_str = f"⭐{cr}" if cr else ""
        print(f"  {Y}{i:<5}{X} {r['name']:<28} {D}{r['cuisine']:<18} {r['city']:<15} ₹{r['price']:<8}{X} {G}{cr_str}{X}")

    print()
    choice = input(f"  {C}Enter # to rate (or 0 to cancel):{X} ").strip()
    if not choice.isdigit() or int(choice) == 0:
        return

    idx = int(choice) - 1
    if idx < 0 or idx >= len(all_rests[:30]):
        print(f"  {R}Invalid choice.{X}")
        return

    selected = all_rests[idx]
    print(f"\n  You visited: {BOLD}{selected['name']}{X}  {D}({selected['cuisine']} · {selected['city']}){X}")

    # Price confirmation
    price_paid = input(f"  {C}Price paid per person (₹) [press Enter to use ₹{selected['price']}]:{X} ").strip()
    if price_paid.isdigit():
        print(f"  {D}(Noted! Avg listed price: ₹{selected['price']}){X}")

    # Rating
    while True:
        rating_input = input(f"  {C}Your rating (1–5):{X} ").strip()
        try:
            rating = float(rating_input)
            if 1 <= rating <= 5:
                break
            print(f"  {R}Please enter between 1 and 5.{X}")
        except ValueError:
            print(f"  {R}Invalid. Enter a number like 4 or 4.5{X}")

    result = cf.add_rating(username, selected["id"], rating)
    print(f"\n  {G}✅ Rating saved!{X} You gave {BOLD}{result['restaurant']}{X} → {Y}{rating}/5{X}")
    print(f"  {D}Model updated. Generating fresh recommendations...{X}")


def show_recommendations(username: str):
    """Show personalised recommendations for the user."""
    print(f"\n{LINE}")
    print(f"{BOLD}  🌟 Your Personalised Recommendations{X}")
    print(LINE)

    # Optional filters
    print(f"  {D}(Optional) Apply filters:{X}")
    price_input = input(f"  {C}Max price per person ₹ (press Enter to skip):{X} ").strip()
    city_input  = input(f"  {C}City filter (press Enter to skip):{X} ").strip()

    price_max = int(price_input) if price_input.isdigit() else None
    city      = city_input if city_input else None

    method_input = input(f"  {C}Method — [1] User-Based CF  [2] Item-Based CF  (default 1):{X} ").strip()
    method = "item" if method_input == "2" else "user"

    recs = cf.recommend(username, top_n=8, method=method, price_max=price_max, city=city)

    if not recs:
        print(f"\n  {Y}No new restaurants to recommend with these filters.{X}")
        return

    method_label = "Item-Based" if method == "item" else "User-Based"
    print(f"\n  {BOLD}{C}Top picks for you  ({method_label} CF):{X}\n")

    # Split into same-cuisine and cross-cuisine
    same     = [r for r in recs if not r["is_cross_cuisine"]]
    cross    = [r for r in recs if r["is_cross_cuisine"]]

    if same:
        print(f"  {BOLD}Based on your taste:{X}")
        for i, r in enumerate(same, 1):
            show_restaurant(r, i, show_reason=True)

    if cross:
        print(f"  {BOLD}{C}Explore something different:{X}")
        for i, r in enumerate(cross, 1):
            show_restaurant(r, i, show_reason=True)

    # Similar users
    similar = cf.get_similar_users(username, top_n=3)
    if similar:
        similar_str = ", ".join(u["user"] + " (" + str(u["similarity"]) + "★)" for u in similar)
        print(f"  {D}👥 Users with similar taste: {similar_str}{X}")


def show_history(username: str):
    """Show user's rating history."""
    history = cf.get_history(username)
    if not history:
        print(f"\n  {Y}No ratings yet. Visit a restaurant first!{X}")
        return

    print(f"\n{LINE}")
    print(f"{BOLD}  📋 Your Rating History  ({len(history)} restaurants){X}")
    print(LINE)
    history.sort(key=lambda x: x["rating"], reverse=True)
    for r in history:
        stars = f"{'★' * int(r['rating'])}{'☆' * (5-int(r['rating']))}"
        print(f"  {G}{stars}{X}  {r['name']:<28} {D}{r['cuisine']:<18} {r['city']:<15} ₹{r['price']}{X}")


def explore_similar(username: str):
    """Show restaurants similar to one the user loved."""
    history = cf.get_history(username)
    loved   = [r for r in history if r["rating"] >= 4]

    if not loved:
        print(f"\n  {Y}Rate some restaurants first!{X}")
        return

    print(f"\n{LINE}")
    print(f"{BOLD}  🔍 Find Similar Restaurants{X}")
    print(LINE)
    print(f"  {D}Your highly-rated restaurants:{X}\n")

    for i, r in enumerate(loved[:10], 1):
        print(f"  {Y}{i}.{X} {r['name']}  {D}({r['cuisine']} · {r['city']}){X}")

    choice = input(f"\n  {C}Pick a # to find similar ones:{X} ").strip()
    if not choice.isdigit():
        return
    idx = int(choice) - 1
    if idx < 0 or idx >= len(loved[:10]):
        return

    selected = loved[idx]
    similar  = cf.get_similar_restaurants(selected["id"], top_n=5)

    print(f"\n  {BOLD}Restaurants similar to {selected['name']}:{X}\n")
    for s in similar:
        print(f"  • {s['name']:<28} {D}{s['cuisine']}{X}  {G}similarity: {s['similarity']}{X}")


def main():
    cls()
    header()

    stats = cf.get_stats()
    print(f"\n  {D}📊 {stats['total_restaurants']} restaurants  |  "
          f"{stats['total_users']} users  |  "
          f"{stats['total_ratings']} ratings  |  "
          f"Avg rating: {stats['avg_rating']}⭐{X}\n")

    # ── Login / Register ──
    print(f"  {BOLD}Welcome! Enter your name to get started.{X}")
    print(f"  {D}(Existing users: Aarav, Priya, Rohan, Sneha, Vikram, Neha, ...){X}\n")
    username = input(f"  {C}Your name:{X} ").strip()

    if not username:
        print(f"  {R}Name cannot be empty.{X}")
        return

    is_new = not cf.user_exists(username)
    if is_new:
        cf.register_user(username)
        print(f"\n  {G}👋 Welcome, {username}! New account created.{X}")
        print(f"  {D}Rate a few restaurants to get personalised recommendations.{X}")
    else:
        history = cf.get_history(username)
        print(f"\n  {G}👋 Welcome back, {username}!{X}  {D}You've rated {len(history)} restaurants.{X}")

    # ── Main Menu ──
    while True:
        print(f"\n{LINE}")
        print(f"  {BOLD}What would you like to do?{X}\n")
        print(f"  {Y}1.{X} 🍴 Rate a restaurant I visited")
        print(f"  {Y}2.{X} 🌟 Get recommendations")
        print(f"  {Y}3.{X} 📋 View my rating history")
        print(f"  {Y}4.{X} 🔍 Find restaurants similar to one I loved")
        print(f"  {Y}5.{X} 📊 System stats")
        print(f"  {Y}0.{X} 🚪 Exit")
        print()
        choice = input(f"  {C}Choose:{X} ").strip()

        if choice == "1":
            rate_restaurant_flow(username)
        elif choice == "2":
            show_recommendations(username)
        elif choice == "3":
            show_history(username)
        elif choice == "4":
            explore_similar(username)
        elif choice == "5":
            s = cf.get_stats()
            print(f"\n  {BOLD}System Stats:{X}")
            print(f"  • Total Restaurants : {s['total_restaurants']}")
            print(f"  • Total Users       : {s['total_users']}")
            print(f"  • Total Ratings     : {s['total_ratings']}")
            print(f"  • Average Rating    : {s['avg_rating']} ⭐")
        elif choice == "0":
            print(f"\n  {G}👋 Thanks for using the Restaurant Recommender! Goodbye.{X}\n")
            break
        else:
            print(f"  {R}Invalid choice. Try again.{X}")


if __name__ == "__main__":
    main()
