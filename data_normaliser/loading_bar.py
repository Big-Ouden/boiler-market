import sys
import time

class Loading_bar :
    def __init__(self, size):
        self.size = size

        self.time_remaining = '?'
        self.begin_time = time.time()
        self.iteration = 0
        self.ratio = 0.0
        
    def print_bar_status(self, current = "") :
        timespan = int(time.time() - self.begin_time)
        self.ratio = self.iteration/self.size

        if timespan == 0 :
            time_remaining = '?'
        else : 
            speed = self.ratio/timespan
            time_remaining = int((1-self.ratio)/speed)
        nb = int(self.ratio*20)
        bar  = nb*"#" + (20-nb)*"-"

        if time_remaining != '?' :
            if time_remaining > 60 :
                sec = time_remaining % 60
                min = time_remaining // 60
                time_remaining = f'{min}min {sec}s'
            else :
                time_remaining = f'{time_remaining}s'
        if int(self.ratio) == 1 :
            sys.stdout.write(f"\rprogress : [{bar}] {int(self.ratio*1000)/10}%                                                                \n")
            sys.stdout.write("Done !\n")

        elif current != "" :
            sys.stdout.write(f"\rprogress : [{bar}] {int(self.ratio*1000)/10}% | time left : {time_remaining} | trying : {current}            ")
        else :
            sys.stdout.write(f"\rprogress : [{bar}] {int(self.ratio*1000)/10}% | time left : {time_remaining}                                 ")

        sys.stdout.flush()
    

    def tick(self, trying = ""):
        self.iteration += 1
        self.print_bar_status(trying)

