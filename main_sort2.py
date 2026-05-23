import csv
import heapq
from operator import itemgetter
import math
import os

def sort_all(key):
    a = key 
    
    with open('data.csv', 'r', encoding='utf-8-sig', newline="") as file:
        reader = csv.reader(file, delimiter=',')
        header = next(reader)
        sum_row = sum(1 for row in reader)
        size_file = math.ceil(sum_row / 100)
    
    with open('data.csv', 'r', encoding='utf-8-sig', newline="") as f:
        reader = csv.reader(f, delimiter=',')
        header = next(reader)
        
        for i in range(100):
            c = 0
            name = f"hepl{i+1}.txt"
            with open(name, 'w', encoding='utf-8-sig', newline="") as f1:               
                write1 = csv.writer(f1, delimiter=',')
                write1.writerow(header)
                for row in reader:
                    write1.writerow(row)
                    c += 1
                    if c >= size_file:
                        break
    
    for i in range(100):
        name = f"hepl{i+1}.txt"
        with open(name, 'r', encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            header = next(reader)
            data = list(reader)
        
        match a:
            case 1:
                data.sort(key=lambda x: float(x[0]))
            case 2:
                data.sort(key=itemgetter(1))
            case 3:
                data.sort(key=itemgetter(2))
            case 4:
                data.sort(key=lambda x: float(x[3]))
            case 5:
                data.sort(key=itemgetter(4))
            case -1:
                data.sort(key=lambda x: float(x[0]), reverse=True)
            case -2:
                data.sort(key=itemgetter(1), reverse=True)
            case -3:
                data.sort(key=itemgetter(2), reverse=True)
            case -4:
                data.sort(key=lambda x: float(x[3]), reverse=True)
            case -5:
                data.sort(key=itemgetter(4), reverse=True)
        
        with open(name, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f, delimiter=',')
            writer.writerow(header)
            writer.writerows(data)
        del data
    
    reader = [f"hepl{i+1}.txt" for i in range(100)]
    open_files = []
    csv_it = []
    
    for name in reader:
        f = open(name, 'r', encoding='utf-8-sig', newline='')
        open_files.append(f)
        r = csv.reader(f)
        next(r)
        csv_it.append(r)
    
    def key_me(row):
        ind_c = abs(a) - 1
        val = row[ind_c]
        if abs(a) in [1, 4]:
            try:
                return float(val)
            except:
                return 0.0
        return val
    
    with open('sorted.txt', 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerow(header)
        
        reverse_me = a < 0
        
        for row in heapq.merge(*csv_it, key=key_me, reverse=reverse_me):
            writer.writerow(row)
    
    for f in open_files:
        f.close()
    
    for i in range(100):
        name = f"hepl{i+1}.txt"
        try:
            os.remove(name)
        except FileNotFoundError:
            pass
    
    return sum(1 for _ in open('sorted.txt', 'r', encoding='utf-8-sig'))