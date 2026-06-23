import cv2
import numpy as np
import io
import os
from PIL import Image, ImageEnhance

_rembg_session = None


def remove_background(input_data):
    global _rembg_session
    from rembg import new_session, remove

    if _rembg_session is None:
        _rembg_session = new_session("u2net")

    return remove(input_data, session=_rembg_session)


def prepare_rembg_input(original_img):
    """缩小给 rembg 的定位图，保留原图用于最终透视变换。"""
    max_side = int(os.getenv("PEST_PREPROCESS_MAX_SIDE", "1280"))
    h, w = original_img.shape[:2]
    longest = max(h, w)
    if longest <= max_side:
        success, encoded = cv2.imencode(".jpg", original_img)
        if not success:
            return None, original_img, 1.0
        return encoded.tobytes(), original_img, 1.0

    scale = max_side / float(longest)
    resized = cv2.resize(original_img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    success, encoded = cv2.imencode(".jpg", resized)
    if not success:
        return None, original_img, 1.0
    return encoded.tobytes(), resized, scale

def imread_any_path(image_path):
    """支持中文路径的图片读取"""
    try:
        img = cv2.imread(image_path)
        if img is not None:
            return img
    except Exception:
        pass
    try:
        buf = np.fromfile(image_path, dtype=np.uint8)
        img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None


def find_yellow_board_corners(original_img):
    """先用黄色区域快速定位粘虫板，避免 CPU 服务器每次都跑 rembg 导致超时。"""
    hsv = cv2.cvtColor(original_img, cv2.COLOR_BGR2HSV)
    lower_yellow = np.array([15, 70, 70])
    upper_yellow = np.array([45, 255, 255])
    yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)

    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    yellow_mask = cv2.morphologyEx(yellow_mask, cv2.MORPH_CLOSE, kernel)
    yellow_mask = cv2.morphologyEx(yellow_mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(yellow_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None

    img_area = original_img.shape[0] * original_img.shape[1]
    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(contour) < img_area * 0.03:
            continue

        hull = cv2.convexHull(contour)
        peri = cv2.arcLength(hull, True)
        for eps in np.linspace(0.01, 0.1, 50):
            approx = cv2.approxPolyDP(hull, eps * peri, True)
            if len(approx) == 4:
                return approx

        rect = cv2.minAreaRect(hull)
        return cv2.boxPoints(rect).astype(np.int32).reshape(4, 1, 2)

    return None


def get_precise_document_corners(image_path):
    print(f"正在处理: {image_path} ...")
    
    # 1. 读取原图（支持中文路径）
    original_img = imread_any_path(image_path)
    if original_img is None:
        print("错误：无法读取图片，请检查路径或编码")
        return None, None

    if os.getenv("PEST_PREPROCESS_FAST", "").lower() in ("1", "true", "yes"):
        fast_pts = find_yellow_board_corners(original_img)
        if fast_pts is not None:
            return original_img, fast_pts
    
    # 2. 【核心步骤】使用 AI 移除背景
    # Rembg 能非常精准地把黄板+夹子+杆子从草地里抠出来
    print("AI 正在去除背景 (可能需要几秒钟)...")
    input_data, work_img, scale = prepare_rembg_input(original_img)
    if input_data is None:
        print("错误：无法编码图片")
        return None, None
    output_data = remove_background(input_data)
    
    # 转为 OpenCV 格式的 Mask
    img_pil = Image.open(io.BytesIO(output_data))
    rembg_mask = np.array(img_pil)[:, :, 3] # 只取 Alpha 通道

    # 3. 【关键优化】去除底部的杆子
    # 杆子是细长的垂直物体。我们用一个横向的结构元素进行“开运算”。
    # 这会保留宽的物体（黄板），去除窄的物体（杆子）。
    # kernel 宽度设为 20 (根据图片分辨率调整，越大去杆子越狠)
    kernel_remove_stick = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
    clean_mask = cv2.morphologyEx(rembg_mask, cv2.MORPH_OPEN, kernel_remove_stick)

    # 3.5 用黄色掩码约束，排除绿色菜叶等背景，避免右下角选到叶子
    hsv = cv2.cvtColor(work_img, cv2.COLOR_BGR2HSV)
    lower_yellow = np.array([15, 80, 80])
    upper_yellow = np.array([40, 255, 255])
    yellow_mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
    kernel_y = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    yellow_mask = cv2.morphologyEx(yellow_mask, cv2.MORPH_CLOSE, kernel_y)
    yellow_mask = cv2.morphologyEx(yellow_mask, cv2.MORPH_OPEN, kernel_y)
    clean_mask = cv2.bitwise_and(clean_mask, yellow_mask)
    clean_mask = cv2.morphologyEx(clean_mask, cv2.MORPH_CLOSE, kernel_y)

    # 4. 寻找轮廓
    contours, _ = cv2.findContours(clean_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        clean_mask = cv2.morphologyEx(rembg_mask, cv2.MORPH_OPEN, kernel_remove_stick)
        contours, _ = cv2.findContours(clean_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        print("未检测到物体")
        return None, None
    c = max(contours, key=cv2.contourArea)
    img_area = work_img.shape[0] * work_img.shape[1]
    if cv2.contourArea(c) < img_area * 0.05:
        clean_mask = cv2.morphologyEx(rembg_mask, cv2.MORPH_OPEN, kernel_remove_stick)
        contours, _ = cv2.findContours(clean_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            c = max(contours, key=cv2.contourArea)

    # 找到最大的轮廓 (黄板)

    # 5. 【核心算法】凸包 (Convex Hull) + 动态四边形拟合
    # 先计算凸包：这就像给黄板套了个橡皮筋，填平夹子中间的空隙
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    
    pts = None
    # 动态调整精度，直到刚好找到 4 个角点
    # 这是一个从粗糙到精细的搜索过程
    for eps in np.linspace(0.01, 0.1, 50):
        approx = cv2.approxPolyDP(hull, eps * peri, True)
        if len(approx) == 4:
            pts = approx
            break
            
    # 如果凸包拟合失败，回退到最小外接矩形 (保底)
    if pts is None:
        print("未找到完美四边形，使用外接矩形保底")
        rect = cv2.minAreaRect(hull)
        pts = cv2.boxPoints(rect)
        pts = np.int0(pts).reshape(4, 1, 2)

    if scale != 1.0:
        pts = (pts.astype(np.float32) / scale).reshape(4, 1, 2)

    return original_img, pts


def shrink_corners_inward(pts, inset_ratio=0.04):
    """
    让四个角点向四边形内部收缩一点，宁愿去掉一点含背景的边缘，也要选得准。
    inset_ratio: 向中心收缩的比例，0.04 表示每点向中心移动 4% 的距离。
    """
    pts = np.array(pts, dtype=np.float32).reshape(4, 2)
    center = pts.mean(axis=0)
    shrunk = pts + (center - pts) * inset_ratio
    return shrunk.astype(np.float32).reshape(4, 1, 2)


def order_points(pts):
    # 坐标排序：左上，右上，右下，左下
    pts = pts.reshape(4, 2)
    rect = np.zeros((4, 2), dtype="float32")
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]
    rect[2] = pts[np.argmax(s)]
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]
    rect[3] = pts[np.argmax(diff)]
    return rect

def four_point_transform(image, pts):
    rect = order_points(pts)
    (tl, tr, br, bl) = rect
    
    # 计算新图宽高
    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))
    
    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))
    
    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, maxHeight - 1],
        [0, maxHeight - 1]], dtype="float32")
    
    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
    return warped

def enhance_scan_effect(image):
    """
    模拟扫描全能王的增强效果：增亮、高对比度
    """
    # 1. 转 PIL 处理颜色更方便
    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    
    # 2. 增强对比度
    enhancer = ImageEnhance.Contrast(img_pil)
    img_pil = enhancer.enhance(1.2) # 提高20%对比度
    
    # 3. 增强亮度
    enhancer = ImageEnhance.Brightness(img_pil)
    img_pil = enhancer.enhance(1.1) # 提高10%亮度
    
    # 4. 增强锐度
    enhancer = ImageEnhance.Sharpness(img_pil)
    img_pil = enhancer.enhance(1.5) 
    
    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

# ================= 运行主程序 =================
import sys

if __name__ == "__main__":
    # 接收命令行参数：python image_pre.py <输入路径> <输出路径>
    if len(sys.argv) < 3:
        print("参数错误！请提供输入路径和输出路径。")
        sys.exit(1)
        
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    
    original, corners = get_precise_document_corners(input_path)

    if original is not None and corners is not None:
        corners_inset_float = shrink_corners_inward(corners, inset_ratio=0.04)
        warped = four_point_transform(original, corners_inset_float)
        result = enhance_scan_effect(warped)
        
        # 将结果保存到 Java 指定的输出路径
        cv2.imwrite(output_path, result)
        print("SUCCESS") # 告诉 Java 执行成功了
    else:
        print("FAILED: 无法定位角点")
        sys.exit(1)
