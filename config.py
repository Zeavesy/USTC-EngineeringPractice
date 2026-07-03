"""集中配置"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# YOLO 模型 (微调后的 63 类水果蔬菜检测模型)
MODEL_NAME = "best.pt"
MODEL_PATH = os.path.join(BASE_DIR, MODEL_NAME)

# 支持检测的水果蔬菜 (键名与模型输出严格一致)
SUPPORTED_FRUITS = {
    "almond":                                     "杏仁",
    "apple":                                      "苹果",
    "apricot":                                    "杏",
    "artichoke":                                  "洋蓟",
    "asparagus":                                  "芦笋",
    "avocado":                                    "牛油果",
    "banana":                                     "香蕉",
    "bean curd/tofu":                             "豆腐",
    "bell pepper/capsicum":                       "甜椒",
    "blackberry":                                 "黑莓",
    "blueberry":                                  "蓝莓",
    "broccoli":                                   "西兰花",
    "brussels sprouts":                           "抱子甘蓝",
    "cantaloup/cantaloupe":                       "哈密瓜",
    "carrot":                                     "胡萝卜",
    "cauliflower":                                "花椰菜",
    "cayenne/cayenne spice/cayenne pepper/cayenne pepper spice/red pepper/red pepper": "辣椒",
    "celery":                                     "芹菜",
    "cherry":                                     "樱桃",
    "chickpea/garbanzo":                          "鹰嘴豆",
    "chili/chili vegetable/chili pepper/chili pepper vegetable/chilli/chilli vegetable/chilly/chilly": "辣椒",
    "clementine":                                 "克莱门氏小柑橘",
    "coconut/cocoanut":                           "椰子",
    "edible corn/corn/maize":                     "玉米",
    "cucumber/cuke":                              "黄瓜",
    "date/date fruit":                            "枣",
    "eggplant/aubergine":                         "茄子",
    "fig/fig fruit":                              "无花果",
    "garlic/ail":                                 "大蒜",
    "ginger/gingerroot":                          "生姜",
    "Strawberry":                                 "草莓",
    "gourd":                                      "葫芦",
    "grape":                                      "葡萄",
    "green bean":                                 "四季豆",
    "green onion/spring onion/scallion":          "葱",
    "Tomato":                                     "番茄",
    "kiwi fruit":                                 "猕猴桃",
    "lemon":                                      "柠檬",
    "lettuce":                                    "生菜",
    "lime":                                       "青柠",
    "mandarin orange":                            "柑橘",
    "melon":                                      "甜瓜",
    "mushroom":                                   "蘑菇",
    "onion":                                      "洋葱",
    "orange/orange fruit":                        "橙子",
    "papaya":                                     "木瓜",
    "pea/pea food":                               "豌豆",
    "peach":                                      "桃子",
    "pear":                                       "梨",
    "persimmon":                                  "柿子",
    "pickle":                                     "腌黄瓜",
    "pineapple":                                  "菠萝",
    "potato":                                     "土豆",
    "prune":                                      "西梅",
    "pumpkin":                                    "南瓜",
    "radish/daikon":                              "萝卜",
    "raspberry":                                  "树莓",
    "strawberry":                                 "草莓",
    "sweet potato":                               "红薯",
    "tomato":                                     "番茄",
    "turnip":                                     "芜菁",
    "watermelon":                                 "西瓜",
    "zucchini/courgette":                         "西葫芦",
}

# 默认阈值: 每种水果库存低于此值时触发告警
DEFAULT_THRESHOLD = 0

# 数据库
DATABASE = os.path.join(BASE_DIR, "detection.db")

# Flask
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
