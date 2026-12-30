#!/usr/bin/env python3
"""interests.json 검사. --online 옵션은 RSS 주소까지 실제로 확인"""
import json, sys
from monitor import CONFIG, fetch_feed


def main():
    try:
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as ex:
        sys.exit(f"읽기 실패: {ex}")
    errors = []
    s, cats = cfg.get("settings", {}), cfg.get("categories", {})

    def strings(v):
        return isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)

    if not strings(s.get("exclude_keywords")):
        errors.append("settings.exclude_keywords는 문자열 목록이어야 합니다")
    for key in ("dedup_ttl_days", "digest_top_n"):
        if type(s.get(key)) is not int or s[key] < 1:
            errors.append(f"settings.{key}는 1 이상의 정수여야 합니다")
    t = s.get("cluster_threshold")
    if type(t) not in (int, float) or not 0 < t <= 1:
        errors.append("settings.cluster_threshold는 0 초과 1 이하여야 합니다")
    if type(s.get("realtime_alert_enabled")) is not bool:
        errors.append("settings.realtime_alert_enabled는 true/false여야 합니다")
    if not isinstance(cats, dict) or not 1 <= len(cats) <= 9:
        errors.append("categories는 1~9개여야 합니다 (디스코드 Embed 한도)")
        cats = {}
    for name, c in cats.items():
        if not strings(c.get("keywords")):
            errors.append(f"{name}.keywords는 문자열 목록이어야 합니다")
        feeds = c.get("feeds")
        if not isinstance(feeds, list) or not feeds:
            errors.append(f"{name}.feeds가 비어 있습니다")
            continue
        for f in feeds:
            if not f.get("name") or not str(f.get("url", "")).startswith(("http://", "https://")):
                errors.append(f"{name}: 피드에는 name과 http(s) url이 필요합니다: {f}")
    if errors:
        sys.exit("\n".join("✗ " + e for e in errors))
    print("✓ 설정 형식 정상")
    if "--online" in sys.argv:
        for name, c in cats.items():
            for f in c["feeds"]:
                try:
                    print(f"✓ {name} / {f['name']}: {len(fetch_feed(f, name, cfg))}건")
                except Exception as ex:
                    print(f"✗ {name} / {f['name']}: {ex}")


if __name__ == "__main__":
    main()
