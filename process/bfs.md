# 一、bfs
```mermaid
graph TD
    A[1] --> B[2]
    A[1] --> C[3]
    B[2] --> D[4]
    C[3] --> E[5]
```

# 二、queue
解释：
队列是 先进先出（FIFO） 的数据结构。
元素按顺序通过 Enqueue 操作进入队列。
元素按顺序通过 Dequeue 操作离开队列。
图中展示了依次入队 1, 2, 3，然后依次出队 1, 2, 3 的过程。
```mermaid
graph TD
    Enqueue1[Enqueue: 1] --> Enqueue2[Enqueue: 2] --> Enqueue3[Enqueue: 3]
    Enqueue3 --> Dequeue1[Dequeue: 1] --> Dequeue2[Dequeue: 2] --> Dequeue3[Dequeue: 3]
```
