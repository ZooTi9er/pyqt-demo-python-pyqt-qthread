import queue

class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None

def bfs(root):
    if root is None:
        return
    
    q = queue.Queue()
    q.put(root)

    while not q.empty():
        node = q.get()
        print(node.data, end=' ')
        
        if node.left is not None:
            q.put(node.left)
        if node.right is not None:
            q.put(node.right)

# 创建二叉树
root = Node(1)
root.left = Node(2)
root.right = Node(3)
root.left.left = Node(4)
root.right.right = Node(5)

# 调用bfs函数
bfs(root)
