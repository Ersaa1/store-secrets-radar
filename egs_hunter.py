import requests
import json

def check_egs():
    host = "https://store-site-backend-static.ak." + "epicgames.com"
    url = host + "/freeGamesPromotions"
    params = {"locale": "en-US", "country": "KZ"}
    
    r = requests.get(url, params=params, timeout=15)
    print(f"[EGS] Status: {r.status_code}")
    
    elements = r.json().get("data", {}).get("Catalog", {}).get("searchStore", {}).get("elements", [])
    print(f"[EGS] Всего записей в каталоге: {len(elements)}\n")

    for game in elements:
        title = game.get("title")
        seller = (game.get("seller") or {}).get("name")
        promos = game.get("promotions") or {}
        
        upcoming = promos.get("upcomingPromotionalOffers") or []
        current = promos.get("promotionalOffers") or []
        
        is_free_upcoming = any(
            offer.get("discountSetting", {}).get("discountPercentage") == 0
            for group in upcoming for offer in group.get("promotionalOffers", [])
        )
        is_free_current = any(
            offer.get("discountSetting", {}).get("discountPercentage") == 0
            for group in current for offer in group.get("promotionalOffers", [])
        )

        if is_free_upcoming or is_free_current or seller == "Epic Dev Test Account":
            status = "🔥 БУДУЩАЯ/СКРЫТАЯ РАЗДАЧА" if is_free_upcoming else "✅ АКТИВНАЯ РАЗДАЧА"
            print(f"{status}: {title}")
            print(f"  ID: {game.get('id')} | Seller: {seller}")
            print(f"  Promos: {json.dumps(promos)}\n")

if __name__ == "__main__":
    check_egs()
