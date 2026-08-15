"""通过 Earth Atlas HTTP API 构建可重复展示的社区业务数据。

数据库写入全部经过用户端或管理端接口；脚本只从本地数据库读取管理员
账户并签发管理令牌，不直接插入业务表。
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta

import httpx

from app.database import SessionLocal
from app.models.species import Species
from app.models.user import User
from app.services.auth_service import create_tokens

API = "http://127.0.0.1:8000/api/v1"
PASSWORD = "EarthAtlasDemo2026!"
random.seed(20260814)


def checked(response: httpx.Response):
    if response.status_code >= 400:
        raise RuntimeError(f"{response.request.method} {response.request.url}: {response.status_code} {response.text[:500]}")
    return response.json() if response.content else None


def admin_headers() -> dict[str, str]:
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.is_admin.is_(True), User.is_active.is_(True)).first()
        if not admin:
            raise RuntimeError("未找到有效管理员账户")
        return {"Authorization": f"Bearer {create_tokens(admin)['access_token']}"}
    finally:
        db.close()


def login_or_register(client: httpx.Client, profile: dict) -> tuple[str, dict]:
    login = client.post(f"{API}/auth/login", json={"email": profile["email"], "password": PASSWORD})
    if login.status_code == 401:
        created = client.post(f"{API}/auth/register", json={"email": profile["email"], "username": profile["username"], "password": PASSWORD, "display_name": profile["name"]})
        checked(created)
        login = client.post(f"{API}/auth/login", json={"email": profile["email"], "password": PASSWORD})
    data = checked(login)
    return data["access_token"], data["user"]


def species_lookup(query: str) -> dict:
    """读取既有物种主数据；社区业务写入仍全部通过 HTTP API。"""
    db = SessionLocal()
    try:
        item = db.query(Species).filter(Species.scientific_name == query).first()
        if not item:
            raise RuntimeError(f"物种库中找不到：{query}")
        return {"id": str(item.id), "scientific_name": item.scientific_name, "common_name_zh": item.common_name_zh}
    finally:
        db.close()


def main() -> None:
    people = [
        ("linye", "林野", "自然观察者", "在自然中行走，用心记录生命的故事。", "中国 · 辽宁 大连"),
        ("chenxi", "陈曦", "候鸟调查志愿者", "清晨和潮汐，是我观察飞羽的时间表。", "中国 · 辽宁 盘锦"),
        ("suxiao", "苏晓", "湿地生态记录者", "关注滨海湿地与水鸟迁徙。", "中国 · 上海 崇明"),
        ("zhouyuan", "周远", "自然摄影师", "保持距离，真实记录，不干扰野生动物。", "中国 · 浙江 杭州"),
        ("tangyu", "唐雨", "植物调查志愿者", "记录城市边缘每一株安静生长的植物。", "中国 · 江苏 南京"),
        ("hechuan", "何川", "昆虫观察者", "夜色中的微小生命同样值得被看见。", "中国 · 四川 成都"),
        ("luolan", "罗岚", "海洋公民科学家", "从潮间带开始理解海洋。", "中国 · 福建 厦门"),
        ("jiangmu", "江牧", "森林巡护志愿者", "长期记录林地动物活动与栖息地变化。", "中国 · 云南 丽江"),
        ("qinmo", "秦墨", "两栖爬行类观察者", "雨夜调查，寻找健康溪流的信号。", "中国 · 广东 深圳"),
        ("yueshan", "岳山", "山地生态观察者", "沿海拔梯度记录物种更替。", "中国 · 青海 西宁"),
        ("baiyu", "白屿", "海岸观察者", "记录海岸生物，也记录人类活动的痕迹。", "中国 · 山东 青岛"),
        ("shenlan", "沈澜", "自然教育导师", "让每一次户外活动都留下可信数据。", "中国 · 北京"),
        ("muyan", "穆言", "兽类调查志愿者", "借助红外相机认识森林里的邻居。", "中国 · 吉林 延边"),
        ("fangzhi", "方芷", "菌物观察者", "雨后入林，记录短暂而重要的子实体。", "中国 · 贵州 贵阳"),
        ("guqing", "顾青", "城市生物多样性记录者", "城市不是自然的反面。", "中国 · 广东 广州"),
        ("xiahe", "夏禾", "农田生态观察者", "关注传粉昆虫和农田边界生境。", "中国 · 河南 郑州"),
        ("wenjing", "闻静", "鸟类环志助理", "用规范记录支持迁徙研究。", "中国 · 河北 秦皇岛"),
        ("songlin", "宋林", "自然保护工作者", "连接公众观察与保护行动。", "中国 · 海南 海口"),
    ]
    profiles = [{"username": username, "email": f"{username}@earthatlas.local", "name": name, "title": title, "bio": bio, "location": location} for username, name, title, bio, location in people]
    resource = "/resource_user_data"
    observation_images = [
        f"{resource}/observations/black-faced-spoonbill.webp", f"{resource}/observations/common-sandpiper.webp",
        f"{resource}/observations/marsh-marigold.webp", f"{resource}/observations/termitomyces.webp",
        f"{resource}/observations/kingfisher-01.jpg", f"{resource}/observations/kingfisher-02.jpg",
        f"{resource}/observations/kingfisher-03.jpg", f"{resource}/observations/deer-01.png",
        f"{resource}/observations/deer-02.png", f"{resource}/observations/deer-03.png",
    ]
    species_queries = ["Platalea minor", "Calidris ptilocnemis", "Clematis orientalis", "Termitomyces eurrhizus", "Alcedo atthis", "Cervus nippon", "Phoca vitulina"]
    places = [
        (38.92, 121.63, "辽宁 · 大连 · 辽东湾海岸"), (39.01, 121.71, "辽宁 · 大连 · 海洋湿地公园"),
        (41.02, 121.78, "辽宁 · 盘锦 · 潮间带湿地"), (31.63, 121.55, "上海 · 崇明 · 东滩湿地"),
        (30.25, 120.15, "浙江 · 杭州 · 西湖湿地"), (24.45, 118.08, "福建 · 厦门 · 五缘湾湿地"),
        (43.21, 128.04, "吉林 · 延边 · 山地森林"), (26.58, 106.71, "贵州 · 贵阳 · 城郊森林"),
    ]
    topics_data = [
        ("迁徙水鸟季", "migratory-waterbirds", "记录迁徙节点与关键停歇地", observation_images[0]),
        ("潮间带生命", "intertidal-life", "观察潮汐塑造的生物群落", observation_images[1]),
        ("身边的植物", "urban-plants", "记录城市与郊野植物", observation_images[2]),
        ("雨后菌物", "forest-fungi", "科学观察菌物子实体", observation_images[3]),
        ("每日观鸟", "daily-birding", "可靠、克制的鸟类观察", observation_images[4]),
        ("森林兽踪", "forest-mammals", "记录兽类与活动痕迹", observation_images[7]),
        ("海岸清洁", "coastal-cleanup", "用分类数据推动源头减量", f"{resource}/events/coastal-cleanup.png"),
        ("自然摄影伦理", "ethical-photography", "保持距离，不诱拍不干扰", observation_images[5]),
        ("公民科学", "citizen-science", "让公众记录成为可信研究数据", f"{resource}/events/citizen-bird-survey.png"),
        ("栖息地修复", "habitat-restoration", "长期监测生态修复成效", f"{resource}/events/spoonbill-conservation.png"),
    ]

    with httpx.Client(timeout=40, trust_env=False) as client:
        checked(client.get("http://127.0.0.1:8000/health"))
        admin = admin_headers()
        tokens: list[str] = []
        users: list[dict] = []
        for index, profile in enumerate(profiles):
            token, user = login_or_register(client, profile); tokens.append(token); users.append(user)
            avatar = f"{resource}/profiles/lin-ye-avatar.png" if index == 0 else observation_images[(index + 4) % len(observation_images)]
            patch = {"display_name": profile["name"], "bio": profile["bio"], "avatar_url": avatar,
                "cover_url": f"{resource}/profiles/lin-ye-cover.png" if index == 0 else f"{resource}/events/{['citizen-bird-survey.png','wetland-birdwatching.png','liaodong-migratory-birds.png','coastal-cleanup.png'][index % 4]}",
                "location_name": profile["location"], "membership_title": profile["title"], "is_verified_observer": index < 12,
                "level": 7 + index % 8, "xp": 2100 + index * 173, "latitude": places[index % len(places)][0], "longitude": places[index % len(places)][1]}
            checked(client.patch(f"{API}/admin/users/{user['id']}/observer-profile", headers=admin, json=patch))

        topics = [checked(client.post(f"{API}/admin/topics", headers=admin, json={"name": name, "slug": slug, "description": desc, "cover_url": cover, "is_featured": True, "sort_order": i})) for i, (name, slug, desc, cover) in enumerate(topics_data)]
        species = [species_lookup(query) for query in species_queries]

        all_observations: list[tuple[dict, int]] = []
        for user_index, (token, user) in enumerate(zip(tokens, users)):
            headers = {"Authorization": f"Bearer {token}"}
            existing = checked(client.get(f"{API}/users/{user['id']}/profile"))["observations"][:7]
            all_observations.extend((record, user_index) for record in existing)
            for item_index in range(len(existing), 7):
                spec = species[(user_index + item_index) % len(species)]
                lat, lng, address = places[(user_index * 2 + item_index) % len(places)]
                observed = datetime.utcnow() - timedelta(days=user_index * 2 + item_index, hours=item_index * 2)
                image_url = observation_images[(user_index + item_index) % len(observation_images)]
                payload = {"species_id": spec["id"], "image_url": image_url, "latitude": lat + random.uniform(-0.018, 0.018), "longitude": lng + random.uniform(-0.018, 0.018), "address": address,
                    "notes": f"在不干扰目标物种的距离完成观察，记录了活动状态、环境与数量变化。第 {item_index + 1} 次标准化记录。",
                    "confidence_score": round(random.uniform(.86, .99), 3), "ai_identified": True, "identified_species_name": spec.get("common_name_zh") or spec["scientific_name"],
                    "weather": ["晴", "多云", "薄雾"][item_index % 3], "temperature": round(random.uniform(12, 27), 1), "altitude_m": round(random.uniform(2, 145), 1), "horizontal_accuracy_m": round(random.uniform(4, 18), 1), "location_source": "device_gps", "location_captured_at": observed.isoformat()}
                record = checked(client.post(f"{API}/observations", headers=headers, json=payload)); all_observations.append((record, user_index))
                checked(client.patch(f"{API}/admin/observations/{record['id']}/verify", headers=admin, json={"status": "pending" if item_index == 2 else "confirmed", "likes_count": random.randint(8, 96), "comments_count": random.randint(1, 18)}))

        posts: list[dict] = []
        for index, (observation, user_index) in enumerate(all_observations[:72]):
            if index % 2: continue
            token = tokens[user_index]; headers = {"Authorization": f"Bearer {token}"}
            image_url = observation["image_url"]
            content = ["今天完成了一次规范观察，主体状态清晰，位置精度满足公民科学记录要求。", "潮水变化很快，这次把环境、行为和数量一起记录下来，方便后续比较。", "没有靠近或投喂目标物种，使用长焦完成拍摄并尽快离开。", "这片生境正在发生季节变化，希望持续记录能提供一些有价值的线索。"][index % 4]
            post = checked(client.post(f"{API}/community/posts", headers=headers, json={"observation_id": observation["id"], "content": content, "images": [{"storage_url": image_url, "thumbnail_url": image_url, "width": 1200, "height": 800}], "location_name": observation.get("address"), "topic_ids": [topics[index % len(topics)]["id"]], "species_ids": [observation["species_id"]], "visibility": "public"}))
            posts.append(post)

        for index, post in enumerate(posts):
            for offset in range(1, 4):
                actor = (index + offset) % len(tokens); headers = {"Authorization": f"Bearer {tokens[actor]}"}
                checked(client.put(f"{API}/community/posts/{post['id']}/like", headers=headers, json={"active": True}))
                if offset == 1: checked(client.put(f"{API}/community/posts/{post['id']}/favorite", headers=headers, json={"active": True}))
                checked(client.post(f"{API}/community/posts/{post['id']}/comments", headers=headers, json={"content": ["记录很完整，感谢分享。", "这个地点我也在持续观察，期待后续变化。", "照片与行为描述对应得很清楚。"][offset - 1]}))

        for index in range(len(users)):
            follower = tokens[index]; target = users[(index + 1) % len(users)]
            checked(client.put(f"{API}/community/users/{target['id']}/follow", headers={"Authorization": f"Bearer {follower}"}, json={"active": True}))
            target2 = users[(index + 3) % len(users)]
            checked(client.put(f"{API}/community/users/{target2['id']}/follow", headers={"Authorization": f"Bearer {follower}"}, json={"active": True}))

        organizations = []
        for name, summary in [("辽东湾自然保护中心", "开展滨海湿地保护、候鸟监测与公众自然教育"), ("城市生物多样性联盟", "连接城市公众观察与长期生态监测"), ("蓝岸公民科学中心", "推动海岸带调查、清洁与源头减量"), ("森林与菌物观察网络", "建立规范的森林生物多样性公众记录"), ("迁徙飞羽研究协作组", "支持东亚—澳大利西亚迁飞区调查")]:
            organizations.append(checked(client.post(f"{API}/admin/organizations", headers=admin, json={"name": name, "summary": summary, "avatar_url": f"{resource}/topics/spoonbill-conservation.png", "is_verified": True})))

        event_images = [f"{resource}/events/liaodong-migratory-birds.png", f"{resource}/events/citizen-bird-survey.png", f"{resource}/events/coastal-cleanup.png", f"{resource}/events/botanical-field-survey.png", f"{resource}/events/wetland-birdwatching.png", f"{resource}/events/spoonbill-conservation.png"]
        event_names = ["辽东湾秋季候鸟观测活动", "迁徙水鸟同步调查日", "海岸带垃圾分类监测行动", "滨海植物样方调查", "城市湿地亲子观鸟", "黑脸琵鹭越冬地守护行动", "潮间带底栖生物调查", "森林菌物规范记录工作坊", "红树林修复区公众监测", "夜间昆虫灯诱观察课"]
        events = []
        for index, name in enumerate(event_names):
            starts = datetime.utcnow() + timedelta(days=12 + index * 6)
            payload = {"title": name, "subtitle": "与自然同行，让每一次观察成为可信数据", "summary": "专业导师带领的公益自然观察与公民科学活动。", "description": "活动包含安全说明、物种识别、标准记录方法与数据分享。参与者应遵守不投喂、不诱拍、不破坏生境的原则。", "cover_url": event_images[index % len(event_images)], "city": ["大连", "盘锦", "青岛", "南京", "上海"][index % 5], "venue": places[index % len(places)][2], "latitude": places[index % len(places)][0], "longitude": places[index % len(places)][1], "starts_at": starts.isoformat(), "ends_at": (starts + timedelta(hours=4)).isoformat(), "registration_deadline": (starts - timedelta(days=2)).isoformat(), "capacity": 30 + index * 5, "status": "published", "event_type": ["nature_observation", "volunteer", "workshop"][index % 3], "participation_mode": "offline", "tags": ["公民科学", "自然教育", "规范观察"], "fee_amount": 0, "fee_note": "公益活动", "audience": "8岁以上亲子、成人及自然观察初学者", "contact_text": "请通过活动咨询提交问题", "organization_id": organizations[index % len(organizations)]["id"], "is_featured": index < 4,
                "schedule": [{"time_label": "07:00", "title": "集合签到", "description": "安全说明与分组", "icon_key": "checkin"}, {"time_label": "07:30", "title": "野外调查", "description": "导师带队完成规范观察", "icon_key": "survey"}, {"time_label": "10:30", "title": "记录分享", "description": "整理并提交有效数据", "icon_key": "record"}, {"time_label": "11:00", "title": "活动结束", "description": "复盘与合影", "icon_key": "finish"}],
                "highlights": [{"title": "专业导师", "description": "全程方法指导", "icon_key": "guide"}, {"title": "规范记录", "description": "数据进入项目库", "icon_key": "record"}, {"title": "公益科普", "description": "理解生境保护", "icon_key": "science"}, {"title": "参与证书", "description": "完成后可获得", "icon_key": "award"}]}
            events.append(checked(client.post(f"{API}/admin/events", headers=admin, json=payload)))

        for event_index, event in enumerate(events):
            for user_index in range(min(8 + event_index, len(tokens))):
                checked(client.post(f"{API}/community/events/{event['id']}/register", headers={"Authorization": f"Bearer {tokens[user_index]}"}))

        mission_names = ["迁徙水鸟调查行动", "海岸海鸟繁殖调查", "海洋生物多样性调查", "外来入侵植物监测", "萤火虫栖息地调查", "海岸带垃圾监测行动", "野生动物路杀调查", "红树林生态修复监测", "城市传粉昆虫调查", "溪流两栖动物调查", "森林兽类红外相机调查", "古树健康公众巡查"]
        for index, name in enumerate(mission_names):
            start = datetime.utcnow() - timedelta(days=20)
            checked(client.post(f"{API}/admin/missions", headers=admin, json={"title": name, "summary": "提交带有时间、位置和清晰主体的真实观察记录。", "description": "记录将经过 AI 初筛与专业审核，符合规范的数据会进入任务统计并形成个人自然贡献。", "image_url": event_images[index % len(event_images)], "category": ["bird", "aquatic", "plant", "insect", "wildlife", "restoration"][index % 6], "scope_type": "national" if index % 3 else "regional", "region_label": ["全国范围", "华东地区", "东北沿海", "华南地区"][index % 4], "status": "active", "mission_type": "special", "target_count": 1000 + index * 200, "xp_reward": 300 + index * 20, "progress_percent": 18 + index * 6, "is_featured": index < 5, "is_long_term": index % 4 == 0, "start_date": start.isoformat(), "end_date": (start + timedelta(days=150)).isoformat(), "organizer_name": organizations[index % len(organizations)]["name"]}))

        print({"users": len(users), "topics": len(topics), "observations": len(all_observations), "posts": len(posts), "organizations": len(organizations), "events": len(events), "missions": len(mission_names), "profile_user_id": users[0]["id"]})


if __name__ == "__main__":
    main()
