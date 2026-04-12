from django.shortcuts import render,redirect
from django.http import HttpResponseRedirect
from django.contrib import messages
from myApp.models import *
from utils.queryhive import*
from utils.getPublicData import *
from utils.getChartData import *

def index(request):
    uname=request.session.get("username")
    userInfo=User.objects.get(username=uname)
    maxNovel,maxReadNum,maxFlowNum,maxRewardNum,maxAuthor=getIndexData()
    xLineData1,yLineData1,yLineData2=getIndexLineChart()
    return render(request,'index.html',{
        'userInfo': userInfo,
        'maxNovel': maxNovel,
        'maxReadNum': maxReadNum,
        'maxFlowNum': maxFlowNum,
        'maxRewardNum': maxRewardNum,
        'maxAuthor': maxAuthor,
        'xLineData1': xLineData1,
        'yLineData1': yLineData1,
        'yLineData2': yLineData2,

    })


def logOut(request):
    request.session.clear()
    return redirect("login")