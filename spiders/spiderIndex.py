import random
import requests
from lxml import etree
import csv
import os
import time
class spider(object):
    def __init__(self):
        self.headers={
            'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36'
        }
    def init(self):
        if not os.path.exists("./tempDetails.csv"):
            with open('./tempDetails.csv', 'w', newline='', encoding='utf-8') as wf:
                write = csv.writer(wf)
                write.writerow(["detailLink"])

    def save_to_csv(self,resultData):
        with open('./tempDetails.csv', 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(resultData)
    def main(self,index):
        #1_44_4_3_2_7
        spiderUrl=f'https://b.faloo.com/y_1_{index}.html'
        print(spiderUrl)
        pageText=requests.get(spiderUrl,headers=self.headers).text
        #print(pageText)
        e=etree.HTML(pageText)
        firstList=e.xpath('//div[@class="centerTwo bodyBorderShadow"]/div[@class="TwoBox02"]/div[@class="TwoBox02_01"]')
        print(len(firstList))
        for alist in firstList:
            secondList=alist.xpath('./div')
            print(secondList)
            detailLink1=secondList[0].xpath('./div[@class="TwoBox02_03"]/a/@href')
            self.save_to_csv(detailLink1)
            detailLink2 = secondList[1].xpath('./div[@class="TwoBox02_03"]/a/@href')
            self.save_to_csv(detailLink2)
            print(detailLink1,detailLink2)
            break



if __name__ == '__main__':

    #spiderObj.init()
    for i in range(1,1000):
        print(i)
        spiderObj = spider()
        spiderObj.main(i)
        time.sleep(random.randint(1, 5))
        #break