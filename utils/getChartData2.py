
from utils.getPublicData import *

def getIndexData():
    novelDataList =list(getnovelData())
    TopReadList =list(getTopRead())
    TopRewardList =list(getTopReward())
    print(TopReadList[0])
    maxNovel=TopReadList[0][1]
    maxReadNum=max([x[10]for x in novelDataList])
    maxFlowNum = max([x[11] for x in novelDataList])
    maxRewardNum = max([x[14] for x in novelDataList])
    maxAuthor=TopRewardList[0][3]
    print(maxNovel,maxReadNum,maxFlowNum,maxRewardNum,maxAuthor)
    return maxNovel,maxReadNum,maxFlowNum,maxRewardNum,maxAuthor


