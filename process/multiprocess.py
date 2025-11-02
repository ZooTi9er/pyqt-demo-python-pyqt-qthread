import multiprocessing
import os

# cSpell:ignore getpid
def f():
    print(os.getpid())

class MyProcess(multiprocessing.Process):
    def run(self):
        f()

if __name__ == '__main__':
    multiprocessing.freeze_support()
    
    print(os.getpid())
    breakpoint()    
    p = multiprocessing.Process(target=f)
    p.start()
    p.join()
    
    p = MyProcess()
    p.start()
    p.join()
