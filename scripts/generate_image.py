import os
import sys
import time
import argparse
import requests
from pathlib import Path
from dotenv import load_dotenv, find_dotenv

# 安装 SDK: pip install 'volcengine-python-sdk[ark]'
from volcenginesdkarkruntime import Ark 

def download_image(url, output_dir):
    """下载图片到指定的本地目录并返回保存的物理路径"""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = int(time.time() * 1000)
    # Generate a readable filename
    filename = f"img_{timestamp}.png"
    filepath = Path(output_dir) / filename
    
    print(f"🌍 正在下载图片流到本地: {filepath}")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    with open(filepath, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            
    return filepath.absolute()

def main():
    parser = argparse.ArgumentParser(description="Volcengine SeeDream 5.0 Image Generator")
    parser.add_argument("--prompt", type=str, required=True, help="图片的 Prompt 描述词")
    parser.add_argument("--model", type=str, default="doubao-seedream-5-0-260128", help="模型Endpoint或ID")
    parser.add_argument("--output_dir", type=str, default="images", help="图片保存目录")
    parser.add_argument("--size", type=str, default="1024x1024", help="图片分辨率大小，支持如 1024x1024, 768x1024 等")
    args = parser.parse_args()

    # 载入环境变量 (从当前项目或者父目录的 .env 文件中找)
    load_dotenv(find_dotenv())

    volc_api_key = os.getenv('VOLC_API_KEY') or os.getenv('ARK_API_KEY')
    if not volc_api_key:
        print("❌ 错误：缺少 VOLC_API_KEY 环境变量。请确保在 .env 文件中设置了有效的 Key。")
        sys.exit(1)

    print("🚀 正在初始化火山引擎 Ark Client (SeeDream 5.0)...")
    client = Ark(
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        api_key=volc_api_key, 
    )
    
    print(f"🎨 正在请求火山引擎生成图片...")
    print(f" - Prompt: {args.prompt}")
    print(f" - Model:  {args.model}")
    print(f" - Size:   {args.size}")
    
    try:
        images_response = client.images.generate(
            model=args.model,
            prompt=args.prompt,
            size=args.size,
            output_format="png",
            response_format="url",
            watermark=False
        )
        
        # 提取 URL（Ark API 通常返回与 OpenAI 类似的格式）
        img_url = images_response.data[0].url
        print(f"✅ 云端生成成功！图片 URL: {img_url}")
        
        # 自动下载到本地以便 OpenClaw 直接使用
        local_path = download_image(img_url, args.output_dir)
        print("\n✨ ==================== 处理完成 ==================== ✨")
        print(f"📄 本地绝对路径：\n{local_path}")
        print("========================================================\n")
        
    except Exception as e:
        print(f"❌ 发生网络或 API 错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
