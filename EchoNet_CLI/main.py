from pathlib import Path
import sys


def read_friends(filename):
    friends={}
    with open(filename,encoding="utf-8") as file:
        file.readline()
        for line in file:
            row=line.strip().split(",")
            name=row[0]
            friends[name]=[]
            for friend in row[1:]:
                if friend:
                    friends[name].append(friend)
    return friends
def shortest_path(friends,start,end):
    queue=[[start]]
    seen={start}
    index=0
    while index<len(queue):
        path=queue[index]
        index+=1
        person=path[-1]
        if person==end:
            return path
        for friend in friends[person]:
            if friend not in seen:
                seen.add(friend)
                queue.append(path+[friend])
    return []
def spread(friends,start):
    current=[start]
    seen={start}
    number=0
    while current:
        print("第",number,"轮：","、".join(current),sep="")
        following=[]
        for person in current:
            for friend in friends[person]:
                if friend not in seen:
                    seen.add(friend)
                    following.append(friend)
        current=following
        number+=1
    print("共覆盖",len(seen),"人",sep="")
def main():
    print("EchoNet命令行版")
    filename=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("demo.csv")
    friends=read_friends(filename)
    edges=0
    for name in friends:
        edges+=len(friends[name])
    print(len(friends),"个节点，",edges,"条有向边",sep="")
    while True:
        print("1查询最短路径、2模拟信息传播、0退出")
        action=input("请选择：")
        if action=="0":
            break
        if action!="1" and action!="2":
            continue
        start=input("起点姓名：").strip()
        if start not in friends:
            print("名单中没有这个姓名")
            continue
        if action=="2":
            spread(friends,start)
        else:
            end=input("终点姓名：").strip()
            path=shortest_path(friends,start,end)
            if path:
                print("→".join(path))
                print("最少经过",len(path)-1,"条边",sep="")
            else:
                print("沿提名方向无法到达")
if __name__=="__main__":
    main()
