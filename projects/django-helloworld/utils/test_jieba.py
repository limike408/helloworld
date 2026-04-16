import jieba
print(jieba.__version__)

text = "我爱北京天安门"
seg_list = jieba.cut(text, cut_all=True)
print("全模式: " + "/ ".join(seg_list))