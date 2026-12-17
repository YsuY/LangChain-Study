from .apple import info as apple_info, func1
from .banana import info as banana_info

#예) import fruits
#예) from fruits import apple_info, banana_info
#예) form fruits import * # * : 다 가져옴 or _all__에 등록한 것만 가져옴
__all__ = ["apple_info", "banana_info"]
