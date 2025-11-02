import queue

q = queue.Queue()

for i in range(10):
    q.put(i)

while not q.empty():
    data = q.get()
    print(data, end=' ')

print()
#print(dir(q))
#print(type(q))
