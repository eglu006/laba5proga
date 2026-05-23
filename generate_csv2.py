import csv
import random
from datetime import *
import itertools
import os

header = ['id', 'nameValute', 'openData', 'count', 'closeData']
name = ['$', 'Rub', 'Euro', 'TON', 'yen', 'franc', 'rupee', 'yuan', 'pound', 'tugrik']
name_next = itertools.cycle(name)

def generate(a):
    if a <= 0:
        raise ValueError("Размер должен быть больше 0")
    
    k = 0.7
    size = a * 1024 * 1024 * 1024
    size_now = 0
    row_c = 0
    
    start = date(1900, 1, 1)
    end = date(2026, 12, 31)
    
    with open('data.csv', 'w', encoding='utf-8-sig', newline='') as file:
        write = csv.writer(file, delimiter=',')
        write.writerow(header)
        
        while size_now < size:
            count = round(random.uniform(0, 1000), 2)
            random_data = start + timedelta(days=random.randint(0, (end - start).days))
            random_data_end = start + timedelta(days=random.randint(0, (end - start).days))
            
            if random_data > random_data_end:
                random_data, random_data_end = random_data_end, random_data
            
            if random.random() < k:
                var2 = ""
            else:
                var2 = random_data_end
                
            write.writerow([row_c, next(name_next), random_data, count, var2])
            row_c += 1
            
            if row_c % 10000 == 0:
                size_now = os.path.getsize('data.csv')
                progress = round((size_now / size) * 100)
                print(progress)
    return row_c