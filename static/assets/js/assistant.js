/**
 * 小鲸助手 - 页面提示版
 * 功能：鲸鱼头像常驻，进入页面时弹出提示气泡，几秒后气泡消失
 */

(function() {
  // ===== 配置 =====
  const Config = {
    name: '小助手',
    avatar: '', // 使用图片替代emoji
    
    // 各页面的提示语
    tips: {
      'index': [
        '欢迎回来！这里有核心数据概览~ 📊',
        'TOP作者赞赏、月票排行都在这里！'
      ],
      'typeChart': [
        '类型分析页面~ 看看哪种类型最受欢迎！📈',
        '不同类型的表现对比一目了然~'
      ],
      'InfoChart': [
        '信息分析页面~ 阅读量和字数分布！📉',
        '发现高潜力区间在哪里~'
      ],
      'wordCloud': [
        '词云图来啦！3D旋转效果超酷~ ☁️',
        '热门关键词一眼看出！'
      ],
      'visualization': [
        '关系脉络图~ 作者和类型的关联网络！🕸️',
        '跨类型创作规律在这里~'
      ],
      'radar': [
        '竞争力分析！雷达图对比超直观~ 🎯',
        '优势和提升空间一看就懂！'
      ],
      'tableData': [
        '数据浏览页面~ 所有小说数据！📋',
        '可以筛选和收藏喜欢的小说~'
      ],
      'collectData': [
        '我的收藏~ 你关注的小说！⭐',
        '追踪收藏小说的数据变化吧~'
      ],
      'selfInfo': [
        '个人信息页面~ 可以修改资料！👤',
        '头像、昵称都可以更新~'
      ],
      'lead': [
        '导航中心！转到哪里就去哪里~ 🧭',
        '滚轮或方向键控制转盘~'
      ]
    }
  };
  
  // ===== 创建常驻头像 =====
  function createAvatar() {
    const container = document.createElement('div');
    container.id = 'assistant-container';
    container.innerHTML = `
      <style>
        #assistant-container {
          position: fixed;
          top: 30px;
          right: 30px;
          z-index: 9999;
          font-family: 'Microsoft YaHei', sans-serif;
          perspective: 1000px;
        }
        
        .assistant-avatar {
          width: 60px;
          height: 60px;
          border-radius: 50%;
          overflow: hidden;
          animation: float3d 4s ease-in-out infinite;
          cursor: default;
          box-shadow: 0 8px 25px rgba(99, 212, 212, 0.4);
          transform-style: preserve-3d;
        }
        
        .assistant-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          transform-style: preserve-3d;
          animation: rotate3d 8s linear infinite;
        }
        
        @keyframes float3d {
          0%, 100% { 
            transform: translateY(0) rotateX(0deg) rotateY(0deg); 
          }
          25% { 
            transform: translateY(-8px) rotateX(5deg) rotateY(10deg); 
          }
          50% { 
            transform: translateY(-12px) rotateX(0deg) rotateY(0deg); 
          }
          75% { 
            transform: translateY(-6px) rotateX(-5deg) rotateY(-10deg); 
          }
        }
        
        @keyframes rotate3d {
          0% { transform: rotateY(0deg) scale(1); }
          50% { transform: rotateY(180deg) scale(1.05); }
          100% { transform: rotateY(360deg) scale(1); }
        }
        
        .assistant-avatar:hover {
          animation-play-state: paused;
        }
        
        .assistant-avatar:hover img {
          animation-play-state: paused;
          transform: rotateY(0deg) scale(1.1);
        }
        
        .tip-bubble {
          position: absolute;
          top: 10px;
          right: 75px;
          max-width: 260px;
          padding: 14px 18px;
          background: rgba(176, 235, 212, 0.7);
          border-radius: 16px 16px 16px 4px;
          color: #1a3a3a;
          font-size: 14px;
          line-height: 1.5;
          box-shadow: 0 6px 25px rgba(0, 0, 0, 0.15);
          animation: bubbleIn 0.4s ease, bubbleOut 0.4s ease 4.6s forwards;
        }
        
        .tip-bubble::after {
          content: '';
          position: absolute;
          top: 15px;
          right: -8px;
          width: 0;
          height: 0;
          border-top: 8px solid transparent;
          border-bottom: 8px solid transparent;
          border-left: 10px solid rgba(176, 235, 212, 0.7);
        }
        
        @keyframes bubbleIn {
          from {
            opacity: 0;
            transform: translateX(15px) scale(0.9);
          }
          to {
            opacity: 1;
            transform: translateX(0) scale(1);
          }
        }
        
        @keyframes bubbleOut {
          from {
            opacity: 1;
            transform: translateX(0) scale(1);
          }
          to {
            opacity: 0;
            transform: translateX(15px) scale(0.9);
          }
        }
      </style>
      
      <div class="assistant-avatar">
        <img src="/static/assets/images/assistant/anime.png?v=20260409d" alt="小助手" />
      </div>
    `;
    
    document.body.appendChild(container);
    return container;
  }
  
  // ===== 显示提示气泡 =====
  function showTip(container) {
    // 获取当前页面
    const path = window.location.pathname;
    let pageName = 'index';
    
    for (const key of Object.keys(Config.tips)) {
      if (path.includes(key)) {
        pageName = key;
        break;
      }
    }
    
    const tips = Config.tips[pageName];
    const tip = tips[Math.floor(Math.random() * tips.length)];
    
    // 创建气泡
    const bubble = document.createElement('div');
    bubble.className = 'tip-bubble';
    bubble.textContent = tip;
    
    container.appendChild(bubble);
    
    // 5秒后移除气泡
    setTimeout(() => {
      bubble.remove();
    }, 5000);
  }
  
  // ===== 初始化 =====
  const container = createAvatar();
  
  // 延迟1.5秒显示提示
  setTimeout(() => {
    showTip(container);
  }, 1500);
  
})();
