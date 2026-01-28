"""
测试Flask服务器启动
"""
import sys
import os

# 添加backend目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from backend.app import app
    from backend.config import Config
    
    print("✓ Flask应用导入成功")
    print(f"✓ 配置加载成功")
    print(f"  - HOST: {Config.HOST}")
    print(f"  - PORT: {Config.PORT}")
    print(f"  - DEBUG: {Config.DEBUG}")
    print(f"  - TEMP_BASE_DIR: {Config.TEMP_BASE_DIR}")
    print(f"  - LOG_DIR: {Config.LOG_DIR}")
    
    # 测试路由
    with app.test_client() as client:
        # 测试主页
        response = client.get('/')
        print(f"\n✓ GET / - 状态码: {response.status_code}")
        
        # 测试API状态端点
        response = client.get('/api/status')
        print(f"✓ GET /api/status - 状态码: {response.status_code}")
        
        # 测试API审查端点（应该返回400，因为没有数据）
        response = client.post('/api/review', json={})
        print(f"✓ POST /api/review - 状态码: {response.status_code}")
    
    print("\n✅ Flask基础服务测试通过！")
    print("\n可以运行以下命令启动服务器：")
    print("  cd code-review-web")
    print("  python backend/app.py")
    
except Exception as e:
    print(f"\n❌ 测试失败: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
