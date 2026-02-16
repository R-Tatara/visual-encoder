import cv2
import numpy as np
import pyrealsense2 as rs


# Configuration
WIDTH = 640
HEIGHT = 480
FPS = 30
MM_PER_PX = 0.5  # 1pxあたりの長さ(mm)
ROI = (200, 100, 240, 280)  # Region of Interest (x, y, w, h)

# Farneback Optical Flow Parameters
FB_PARAMS = dict(
    pyr_scale=0.5, levels=3, winsize=15,
    iterations=3, poly_n=5, poly_sigma=1.2, flags=0
)


def setup_realsense():
    """RealSenseパイプラインを初期化して開始する"""
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, WIDTH, HEIGHT, rs.format.bgr8, FPS)
    pipeline.start(config)
    return pipeline


def get_frame(pipeline):
    """パイプラインからフレームを取得し、numpy配列として返す"""
    frames = pipeline.wait_for_frames()
    color_frame = frames.get_color_frame()
    if not color_frame:
        return None
    return np.asanyarray(color_frame.get_data())


def preprocess_frame(frame_bgr):
    """フレームをグレースケール変換し、ROIを抽出する"""
    curr_gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    x, y, w, h = ROI
    roi_gray = curr_gray[y:y+h, x:x+w]
    return roi_gray


def calculate_speed(prev_gray, curr_gray):
    """
    オプティカルフローを計算し、移動速度(mm/s)を算出する
    戻り値: (flow, speed_mm_s)
    """
    flow = cv2.calcOpticalFlowFarneback(
        prev_gray, curr_gray, None, **FB_PARAMS
    )

    # 速度演算
    # flow[..., 0] = x方向, flow[..., 1] = y方向
    mag_x = flow[..., 0]

    # 外れ値除去: メディアン（中央値）を採用して突発的なノイズを抑制
    avg_px_per_frame = np.median(mag_x)

    # 速度変換: [px/frame] * [mm/px] * [frames/sec] = mm/s
    speed_mm_s = avg_px_per_frame * MM_PER_PX * FPS

    return flow, speed_mm_s


def draw_debug_info(frame_bgr, flow, speed_mm_s):
    """デバッグ情報を描画する"""
    debug_img = frame_bgr.copy()
    x, y, w, h = ROI

    # ROI枠の描画
    cv2.rectangle(debug_img, (x, y), (x+w, y+h), (0, 255, 0), 2)

    # ベクトルの可視化 (グリッド表示)
    step = 20
    # ROI内でのループ
    roi_h, roi_w = flow.shape[:2]

    for gy in range(0, roi_h, step):
        for gx in range(0, roi_w, step):
            fx, fy = flow[gy, gx]
            # 描画座標はROIのオフセット(x, y)を加算
            pt1 = (x + gx, y + gy)
            pt2 = (int(x + gx + fx * 3), int(y + gy + fy * 3))
            cv2.line(debug_img, pt1, pt2, (0, 255, 255), 1)

    # 数値オーバーレイ
    cv2.putText(debug_img, f"Speed: {speed_mm_s:.1f} mm/s", (20, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

    return debug_img


def main():
    try:
        pipeline = setup_realsense()
    except Exception as e:
        print(f"Error: Camera not found. {e}")
        return

    prev_gray = None

    try:
        while True:
            # フレーム取得
            frame_bgr = get_frame(pipeline)
            if frame_bgr is None:
                continue

            # 前処理 (ROI抽出)
            roi_gray = preprocess_frame(frame_bgr)

            if prev_gray is not None:
                # 速度計算
                flow, speed_mm_s = calculate_speed(prev_gray, roi_gray)

                # デバッグ表示
                debug_img = draw_debug_info(frame_bgr, flow, speed_mm_s)
                cv2.imshow("Visual Encoder", debug_img)

            prev_gray = roi_gray

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        pipeline.stop()
        cv2.destroyAllWindows()
        print("\nSystem stopped.")


if __name__ == "__main__":
    main()