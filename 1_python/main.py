# main.py

import fruits #import : fruit 클래스 가져다 쓰게 함
from fruits import apple_info, banana_info, func1
# from fruits.apple import func1
# from fruits import * # __all__에 등록된 것만 가져옴

fruits.print_fruit("사과")

result = fruits.add_quantity(10, 5)
print(result)

apple = fruits.Fruit("사과", 10)
apple.print_info()


print("*" * 30)
print(apple_info())
print(banana_info())
print(func1())