import time
from steam.client import SteamClient
from steam.enums import EResult

WATCH_APPS = [730, 570, 1422450]

def run_spy(duration_sec=120):
    client = SteamClient()
    print("[Steam PICS] Загружаем список серверов Valve...")
    client.cm_servers.bootstrap_from_webapi()
    
    # Отбираем WebSocket-серверы (протокол 2 = WebSocket)
    ws_servers = [s for s in client.cm_servers if len(s) >= 3 and s[2] == 2]
    print(f"[Steam PICS] Найдено WebSocket-шлюзов: {len(ws_servers)}")

    for addr in ws_servers[:10]:
        print(f"[Steam PICS] Пробуем {addr[0]}:{addr[1]}...")
        if client.connect(addr[:2]):
            res = client.anonymous_login()
            print(f"[Steam PICS] Статус входа: {res}")
            if res == EResult.OK and client.logged_on:
                break
            client.disconnect()
        time.sleep(1)

    if not client.logged_on:
        print("[Steam PICS] Valve отклонила вход с IP дата-центра Azure (GitHub Actions).")
        return

    print("\n--- ПРОВЕРКА СКРЫТЫХ ВЕТОК РАЗРАБОТЧИКОВ ---")
    info = client.get_product_info(apps=WATCH_APPS)
    for app_id, app_data in info.get("apps", {}).items():
        name = app_data.get("common", {}).get("name", f"App {app_id}")
        branches = app_data.get("depots", {}).get("branches", {})
        print(f"Игра: {name} ({app_id}) -> Ветки: {list(branches.keys())}")

    print(f"\n--- МОНИТОРИНГ ЖИВОГО ПОТОКА PICS ({duration_sec} сек) ---")
    last_change = 0
    end_time = time.time() + duration_sec

    while time.time() < end_time and client.connected:
        changes = client.get_changes_since(last_change, app_changes=True, package_changes=True)
        
        if changes and changes.current_change_number != last_change:
            last_change = changes.current_change_number
            print(f"[Changelist #{last_change}] Игр: {len(changes.app_changes)} | Пакетов: {len(changes.package_changes)}")
            
            pkg_ids = [p.packageid for p in changes.package_changes]
            if pkg_ids:
                p_info = client.get_product_info(packages=pkg_ids[:25])
                for sub_id, pkg in p_info.get("packages", {}).items():
                    if pkg.get("billingtype") == 12:
                        print(f"  [🔥 СЕКРЕТНЫЙ ПРОМО-ПАКЕТ] SubID: {sub_id} | AppIDs: {pkg.get('appids')}")

            app_ids = [a.appid for a in changes.app_changes]
            if app_ids:
                a_info = client.get_product_info(apps=app_ids[:20])
                for app_id, app in a_info.get("apps", {}).items():
                    common = app.get("common", {})
                    name = common.get("name", "")
                    if "ValveTestApp" in name or not name:
                        print(f"  [🕵️ СКРЫТОЕ ПРИЛОЖЕНИЕ] AppID: {app_id} | Имя: {name or 'Скрыто'}")

        time.sleep(3)

    client.logout()
    print("\n[Steam PICS] Разведка завершена.")

if __name__ == "__main__":
    run_spy(duration_sec=120)
