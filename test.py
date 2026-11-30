import sys
import img_search_utils
import time
from button_func import *
import win32gui
from PIL import ImageGrab,ImageEnhance,Image,ImageOps,ImageFilter
import utils

# result=img_search_utils.find_hsv_center(1749, 701, 41, 37, lower=(14, 176, 60), upper=(26, 249, 183), min_area=300) #주황색 hsv 공격 중
# print(result)
# img_search_utils.preprocess_image("chk_temp.png", "chk.png")

# match_list=["map_clicked"]
# match_result=img_search_utils.img_matchTemplate(match_list, 1179, 92, 286, 236)
# print(match_result)

time.sleep(3)
mouseWheel(-1, delay=0)
