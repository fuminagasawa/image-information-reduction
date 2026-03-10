
# 様々な色空間での色情報サブサンプリング食べ比べ



import cv2
import sys


# 画像をチャンネル分割して、指定されたレートでサブサンプリングする
def splot_and_subsample_channel( image_src, color_space, rates, interpolation=cv2.INTER_AREA):

    # Convert the image from BGR to the specified color space
    if color_space == 'YCbCr':
        image_converted = cv2.cvtColor(image_src, cv2.COLOR_BGR2YCrCb)
    elif color_space == 'HSV':
        image_converted = cv2.cvtColor(image_src, cv2.COLOR_BGR2HSV)
    elif color_space == 'Lab':
        image_converted = cv2.cvtColor(image_src, cv2.COLOR_BGR2Lab)
    elif color_space == 'XYZ':
        image_converted = cv2.cvtColor(image_src, cv2.COLOR_BGR2XYZ)
    else:
        raise ValueError(f"Unsupported color space:{color_space}.")

    #print(f"image_converted_shape:{image_converted.shape}")

    # Split the channels
    channels = cv2.split(image_converted)

    # Subsample each channel according to the specified rates
    subsampled_channels = [None] * len(channels)
    for i in range(len(channels)):
        subsampled_channels[i] = cv2.resize(channels[i], (0, 0), fx=rates[i], fy=rates[i], interpolation=interpolation)

    return subsampled_channels



# 画像のサブサンプリングされたチャンネルを元のサイズにリサンプリングしてマージする
def resubample_channels_and_merge( subsampled_channels, color_space, original_size, interpolation=cv2.INTER_AREA):

    # リサンプリングして元のサイズに戻す
    resampled_channels = [None] * len(subsampled_channels)
    for i in range(len(subsampled_channels)):
        resampled_channels[i] = cv2.resize(subsampled_channels[i], (original_size[1], original_size[0]), interpolation=interpolation)

    merged_channels = cv2.merge(resampled_channels)

    if color_space == 'YCbCr':
        subsampled_image_bgr = cv2.cvtColor(merged_channels, cv2.COLOR_YCrCb2BGR)
    elif color_space == 'HSV':
        subsampled_image_bgr = cv2.cvtColor(merged_channels, cv2.COLOR_HSV2BGR)
    elif color_space == 'Lab':
        subsampled_image_bgr = cv2.cvtColor(merged_channels, cv2.COLOR_Lab2BGR)
    elif color_space == 'XYZ':
        subsampled_image_bgr = cv2.cvtColor(merged_channels, cv2.COLOR_XYZ2BGR)
    else:
        raise ValueError(f"Unsupported color space:{color_space}.")


    return subsampled_image_bgr

# 圧縮率を計算する
def calc_compression_ratio( original_image, subsampled_channels):

    original_size = sys.getsizeof(original_image)

    data_size_compressed = 0
    for sc in subsampled_channels:
        data_size_compressed += sys.getsizeof(sc)

    return data_size_compressed / original_size

# YCbCr, HSV, XYZの各色空間での色情報サブサンプリング
def color_subsampling_YCbCr(image_src, rate_Y=1.0, rate_Cb=0.5, rate_Cr=0.5):

    subsampled_channels = splot_and_subsample_channel( image_src, color_space='YCbCr', rates=[rate_Y, rate_Cb, rate_Cr])
    subsampled_image_bgr = resubample_channels_and_merge( subsampled_channels, color_space='YCbCr', original_size=image_src.shape)
    compression_ratio = calc_compression_ratio( image_src, subsampled_channels)
    
    return subsampled_image_bgr, compression_ratio

# HSVの色情報サブサンプリング
def color_subsampling_HSV(image_src, rate_H=0.5, rate_S=0.5, rate_V=1.0):

    subsampled_channels = splot_and_subsample_channel( image_src, color_space='HSV', rates=[rate_H, rate_S, rate_V])
    subsampled_image_bgr = resubample_channels_and_merge( subsampled_channels, color_space='HSV', original_size=image_src.shape)
    compression_ratio = calc_compression_ratio( image_src, subsampled_channels)

    return subsampled_image_bgr, compression_ratio

# XYZの色情報サブサンプリング
def color_subsampling_XYZ(image_src, rate_X=0.5, rate_Y=0.5, rate_Z=1.0):

    subsampled_channels = splot_and_subsample_channel( image_src, color_space='XYZ', rates=[rate_X, rate_Y, rate_Z])
    subsampled_image_bgr = resubample_channels_and_merge( subsampled_channels, color_space='XYZ', original_size=image_src.shape)
    compression_ratio = calc_compression_ratio( image_src, subsampled_channels)

    return subsampled_image_bgr, compression_ratio



if __name__ == "__main__":


    rate_ycbcr_Y = 1.0  
    rate_ycbcr_Cb = 0.1 
    rate_ycbcr_Cr = 0.1 

    rate_H = 1.0
    rate_S = 0.1
    rate_V = 1.0  

    rate_X = 1.0
    rate_Y = 1.0
    rate_Z = 0.1

    # camera
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        data_size_src = sys.getsizeof(frame)


        # Apply color subsampling to the captured frame
        subsampled_YCbCr_frame, compression_ratio_YCbCr = color_subsampling_YCbCr(frame, rate_Y=rate_ycbcr_Y, rate_Cb=rate_ycbcr_Cb, rate_Cr=rate_ycbcr_Cr)
        subsampled_HSV_frame  , compression_ratio_HSV   = color_subsampling_HSV  (frame, rate_H=rate_H, rate_S=rate_S, rate_V=rate_V)
        subsampled_XYZ_frame  , compression_ratio_XYZ   = color_subsampling_XYZ  (frame, rate_X=rate_X, rate_Y=rate_Y, rate_Z=rate_Z)

        # Display the original and subsampled frames
        cv2.imshow('Frame Original', frame)
        cv2.imshow(f'Frame Subsampled(Y={rate_ycbcr_Y}:Cb={rate_ycbcr_Cb}:Cr={rate_ycbcr_Cr}) datasize({compression_ratio_YCbCr*100:0.1f}%)', subsampled_YCbCr_frame)
        cv2.imshow(f'Frame Subsampled(H={rate_H}:S={rate_S}:V={rate_V}) datasize({compression_ratio_HSV*100:0.1f}%)', subsampled_HSV_frame)
        cv2.imshow(f'Frame Subsampled(X={rate_X}:Y={rate_Y}:Z={rate_Z}) datasize({compression_ratio_XYZ*100:0.1f}%)', subsampled_XYZ_frame)

        # Exit on 'q' key press
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break



