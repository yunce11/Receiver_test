import numpy as np
import pywt
import json
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt
import struct
from bitarray import bitarray
from pprint import pprint

quantization_levels = [4, 4, 4, 4]
# quantization_levels = [2, 2, 2, 2]
# quantization_levels = [2, 6, 8, 8]
# quantization_levels = [5, 5, 5, 5]

# Huffman 解码函数
def decode_huffman(encoded_bits, huffman_codes):
    # 创建一个逆向的 Huffman 编码字典
    reverse_huffman_codes = {v: k for k, v in huffman_codes.items()}
    
    # 转换 encoded_bits 为字符串表示
    bit_string = encoded_bits.to01()
    
    decoded_symbols = []
    current_code = ""
    
    # 解码 Huffman 编码
    for bit in bit_string:
        current_code += bit
        if current_code in reverse_huffman_codes:
            decoded_symbols.append(reverse_huffman_codes[current_code])
            current_code = ""
    
    return np.array(decoded_symbols)

def decode_huffman_data(file_path):
    with open(file_path, 'rb') as file:

        # 读取卡号（8个字节）
        # card_number = file.read(8).decode('utf-8').rstrip('\x00')  # 去除可能的空字符,gbk
        # print(f"Card Number: {card_number}")

        card_number = 12345678
        
        # 读取起始时间戳（4个字节）
        # start_timestamp = struct.unpack('I', file.read(4))[0]
        # print(f"Start Timestamp: {start_timestamp}")

        start_timestamp = 0
        
        # 读取结束时间戳（4个字节）
        # end_timestamp = struct.unpack('I', file.read(4))[0]
        # print(f"End Timestamp: {end_timestamp}")
        end_timestamp = 0
        # 读取 Huffman 编码字典的数量
        # num_codes = struct.unpack('B', file.read(1))[0]
        num_codes = 4
        print(f"nums_codes:{num_codes}")
        
        huffman_codes = {}
        centers = {}
        encoded_data = {}
        repeat_counts = {}
        encoding_flags = {}
        key_array = ['d1', 'd2', 'd3', 'c3']  # 确保与存储顺序一致
        
        for i in range(num_codes):
            # # 读取缩放因子和最小值
            # scale_factor = struct.unpack('=f', file.read(4))[0]
            # print(f"scale_factor:{scale_factor}")
            # min_center = struct.unpack('=f', file.read(4))[0]
            # print(f"min_center:{min_center}")

            # # 读取缩放因子（float16）
            # scale_factor_data = file.read(2)  # 读取2个字节
            # scale_factor = np.frombuffer(scale_factor_data, dtype=np.float16)[0]
            # print(f"scale_factor: {scale_factor}")

            # # 读取最小值（float16）
            # min_center_data = file.read(2)  # 读取2个字节
            # min_center = np.frombuffer(min_center_data, dtype=np.float16)[0]
            # print(f"min_center: {min_center}")

            # 一次性读取缩放因子和最小值（float16）
            # scale_min_data = np.fromfile(file, dtype=np.float16, count=2)
            # scale_factor = scale_min_data[0]
            # min_center = scale_min_data[1]

            # print(f"scale_factor: {scale_factor}")
            # print(f"min_center: {min_center}")
            
            # 读取中心值数量和中心值
            num_centers = struct.unpack('B', file.read(1))[0]
            # num_centers = quantization_levels[i]
            quantization_levels[i] = num_centers
            print(f"Number of Center Values for {key_array[i]}: {num_centers}")
            scaled_center_values = np.fromfile(file, dtype='float16', count=num_centers)   # python版本为float16，C版本为float32
            print(f"scaled_center_values:{scaled_center_values}")
            # center_values = scaled_center_values * scale_factor + min_center  # 反向缩放
            # print(f"center_values:{center_values}")
            center_values = scaled_center_values.astype(np.float32) / 32767.0
            centers[key_array[i]] = center_values  # 存储恢复的中心值
            print(f"Center Values for {key_array[i]}: {center_values}")
            
            # 读取编码方式
            # encoding_flags[key_array[i]] = struct.unpack('B', file.read(1))[0]

            # 读取 Huffman 编码数量
            num_encodings = struct.unpack('B', file.read(1))[0]
            print(f"Number of Encodings for {key_array[i]}: {num_encodings}")
            code_dict = {}
            repeat_list = []
            # for symbol in range(num_encodings):
            #     code_length = struct.unpack('B', file.read(1))[0]
            #     print(f"code_length:{code_length}")
            #     # 计算需要读取的字节
            #     bytes_needed = (code_length + 7) // 8
            #     # 检查是否有足够的字节可读
            #     current_position = file.tell()
            #     file.seek(0, 2)  # 移到文件末尾
            #     end_position = file.tell()
            #     file.seek(current_position)  # 返回原来位置
                
            #     if end_position - current_position < bytes_needed:
            #         print(f"Not enough bytes to read: required {bytes_needed}, available {end_position - current_position}")
            #         continue  # 或者使用其他错误处理方式
            #     code_bits = bitarray()
            #     code_bits.fromfile(file, (code_length + 7) // 8)  # 读取足够的字节
            #     code_bits = code_bits[:code_length]  # 修剪到实际长度
            #     # print(f"code_bits:{code_bits}")
            #     code_dict[symbol] = code_bits.to01()  # 转换为字符串形式存储
            #     print(f"Huffman Code {symbol}: {code_bits.to01()}")



            # 按频率排序后发送的符号个数即 num_encodings
            defaults_2 = ['0', '1']
            defaults_3 = ['0',  '11',  '10']
            defaults_4 = ['0',  '11',  '100',  '101']
            defaults_5 = ['0',  '11',  '101',  '1000', '1001']
            defaulte_6 = ['0',  '11',  '101',  '1001', '10000', '10001']
            defaults_7 = ['0',  '11',  '101',  '1001', '10001', '100000', '100001']
            defaults_8 = ['0',  '11',  '101',  '1001', '10001', '100001', '1000000', '1000001']
            defaults_9 = ['0',  '11',  '101',  '1001', '10001', '100001', '1000001', '10000000', '10000001']
            if num_encodings == 2:
                codes = defaults_2
            elif num_encodings == 3:
                codes = defaults_3
            elif num_encodings == 4:
                codes = defaults_4
            elif num_encodings == 5:
                codes = defaults_5
            elif num_encodings == 6:
                codes = defaulte_6
            elif num_encodings == 7:
                codes = defaults_7
            elif num_encodings == 8:
                codes = defaults_8
            elif num_encodings == 9:
                codes = defaults_9
            else:
                raise ValueError(f"Unsupported symbol count: {num_encodings}")
            
            # 构建字典：符号索引 0..num_encodings-1 映射到默认码字
            # 注意：解码端收到的中心值顺序已是按频率降序排列，对应符号 0,1,2...
            code_dict = { sym: codes[sym] for sym in range(num_encodings) }
            print(f"Default Huffman Codes for {key_array[i]}: {code_dict}")
            huffman_codes[key_array[i]] = code_dict


            
            # 读取重复次数的数量
            num_counts = struct.unpack('B', file.read(1))[0]
            print(f"Number of Repeat Counts for {key_array[i]}: {num_counts}")
            # 读取重复次数
            for _ in range(num_counts):
                count = struct.unpack('H', file.read(2))[0]
                repeat_list.append(count)
                print(f"Repeat Count for {key_array[i]}: {count}")

            huffman_codes[key_array[i]] = code_dict  # 存储 Huffman 编码字典
            repeat_counts[key_array[i]] = repeat_list
            
            # 读取编码后数据
            encoded_data_length = struct.unpack('H', file.read(2))[0]  # 使用int16来解包长度
            encoded_bits = bitarray()
            encoded_bits.fromfile(file, (encoded_data_length + 7) // 8)  # 读取足够的字节
            encoded_data[key_array[i]] = encoded_bits[:encoded_data_length]  # 修剪到实际长度
            print(f"Encoded Data Length for {key_array[i]}: {encoded_data_length}")
            print(f"Encoded Bits for {key_array[i]}: {encoded_bits.to01()}")
            
        return card_number, start_timestamp, end_timestamp, huffman_codes, centers, encoded_data, repeat_counts, encoding_flags

# 游程解码
def run_length_decode(data, repeat_counts, level):
    """ 进行游程解码 """
    decoded = []
    count_index = 0  # 重复次数列表的索引
    i = 0  # 数据列表的索引

    while i < len(data):
        if data[i] == level:  # 检测到游程编码的标志
            value = data[i + 1]  # 获取重复的值
            count = repeat_counts[count_index]  # 获取重复的次数
            decoded.extend([value] * count)  # 将值重复相应的次数并添加到decoded中
            i += 2  # 跳过标志和值
            count_index += 1  # 移动到下一个重复次数
        else:
            decoded.append(data[i])  # 添加非重复的值
            i += 1  # 移动到下一个元素

    return decoded

# 重构子带系数
def reconstruct_subband(decoded_symbols, centers):
    return np.array([centers[symbol] for symbol in decoded_symbols])

# 逆小波变换函数
def inverse_wavelet_transform(coeffs, wavelet='coif5'):
    return pywt.waverec(coeffs, wavelet)

# 加载滤波后的 npz 文件
# filtered_data_dict = np.load('filtered_wave.npz')
# filtered_wav = filtered_data_dict['wave']
# filtered_wav = [-0.003716, 0.001229, -0.000326, 0.000079, -0.000044, 0.000015, -0.000005, 0.000035, -0.000045, 0.000048, -0.000060, 0.000023, -0.000022, 0.000021, -0.000019, 0.000057, -0.000066, 0.000017, -0.000013, 0.000021, -0.000044, 0.000042, -0.000010, -0.000005, 0.000009, -0.000017, -0.000023, 0.000002, 0.000020, -0.000004, 0.000027, -0.000069, 0.000043, -0.000016, -0.000020, 0.000036, -0.000025, -0.000013, 0.000056, -0.000070, 0.000023, -0.000018, 0.000021, -0.000023, 0.000032, -0.000008, -0.000043, 0.000051, -0.000070, 0.000073, -0.000069, 0.000024, 0.000054, -0.000083, 0.000042, -0.000019, -0.000020, 0.000060, -0.000073, 0.000063, -0.000047, 0.000016, -0.000010, -0.000001, -0.000001, 0.000013, -0.000041, 0.000033, -0.000008, -0.000020, 0.000034, -0.000036, -0.000010, 0.000028, -0.000039, 0.000050, -0.000020, 0.000003, -0.000055, 0.000044, -0.000018, 0.000023, 0.000011, -0.000053, 0.000033, -0.000024, 0.000021, -0.000008, -0.000028, 0.000026, -0.000003, 0.000000, -0.000006, -0.000020, 0.000026, -0.000032, 0.000031, -0.000039, 0.000033, -0.000029, 0.000004, -0.000008, -0.000005, 0.000024, -0.000026, 0.000010, -0.000014, 0.000007, 0.000015, -0.000044, 0.000017, 0.000004, -0.000016, 0.000033, -0.000042, 0.000019, -0.000040, 0.000048, -0.000029, 0.000022, -0.000035, 0.000028, -0.000041, 0.000010, -0.000002, 0.000008, -0.000014, 0.000026, -0.000039, 0.000008, -0.000015, 0.000020, -0.000016, 0.000045, -0.000054, -0.000030, 0.000076, -0.000069, 0.000062, -0.000045, -0.000013, 0.000026, -0.000039, 0.000043, 0.000001, -0.000052, 0.000079, -0.000097, 0.000076, -0.000059, 0.000039, -0.000027, 0.000028, -0.000036, 0.000009, -0.000003, 0.000004, -0.000006, -0.000017, 0.000034, -0.000010, -0.000035, 0.000056, -0.000092, 0.000101, -0.000068, 0.000038, -0.000042, 0.000019, -0.000012, 0.000005, 0.000021, -0.000038, 0.000031, -0.000056, 0.000036, 0.000027, -0.000050, 0.000046, -0.000072, 0.000034, -0.000025, 0.000078, -0.000068, -0.000005, 0.000000, 0.000011, -0.000003, 0.000003, 0.000025, -0.000061, -0.000003, 0.000047, -0.000010, -0.000002, -0.000051, 0.000168, -0.000654, 0.002157, -0.007099, -0.005464, 0.001488, -0.000388, 0.000060, -0.000011, 0.000063, -0.000027, -0.000010, -0.000026, -0.000022, 0.000051, -0.000028, 0.000046, -0.000054, -0.000018, 0.000028, -0.000028, 0.000051, -0.000031, 0.000016, -0.000102, 0.000101, -0.000021, 0.000018, -0.000021, -0.000040, 0.000036, -0.000040, 0.000055, 0.000002, -0.000065, 0.000056, -0.000071, 0.000066, -0.000033, 0.000027, -0.000012, -0.000042, 0.000015, 0.000020, 0.000016, -0.000056, 0.000007, 0.000011, -0.000011, 0.000042, -0.000044, 0.000003, -0.000042, 0.000046, 0.000002, -0.000030, 0.000062, -0.000105, 0.000067, -0.000030, 0.000018, 0.000034, -0.000083, 0.000052, -0.000060, 0.000052, 0.000025, -0.000043, 0.000025, -0.000079, 0.000071, -0.000016, -0.000033, 0.000069, -0.000101, 0.000067, -0.000053, 0.000018, 0.000013, 0.000008, -0.000046, 0.000026, -0.000000, -0.000036, 0.000055, -0.000024, 0.000001, 0.000010, -0.000015, -0.000083, 0.000060, 0.000016, 0.000024, -0.000086, 0.000087, -0.000093, 0.000075, -0.000001, -0.000045, 0.000045, -0.000048, 0.000012, -0.000006, 0.000003, 0.000022, -0.000033, 0.000023, -0.000014, -0.000019, 0.000026, -0.000039, 0.000051, -0.000036, 0.000006, -0.000004, -0.000006, 0.000003, -0.000001, 0.000017, -0.000043, 0.000012, -0.000002, 0.000015, -0.000013, 0.000002, -0.000004, -0.000034, 0.000036, -0.000031, 0.000041, -0.000004, -0.000037, 0.000020, -0.000027, 0.000010, 0.000011, 0.000002, 0.000008, -0.000056, 0.000041, -0.000037, 0.000051, -0.000006, -0.000048, 0.000009, 0.000051, 0.000063, -0.000101, -0.000037, 0.000364, -0.000151, -0.000246, 0.000067, -0.000048, 0.000056, -0.000047, 0.000034, -0.000049, 0.000026, -0.000000, 0.000003, 0.000004, -0.000051, 0.000045, -0.000029, 0.000005, 0.000031, -0.000043, 0.000022, -0.000030, 0.000021, -0.000018, 0.000006, 0.000014, -0.000036, 0.000018, -0.000017, -0.000002, 0.000011, -0.000018, 0.000046, -0.000054, 0.000024, -0.000017, -0.000010, 0.000013, 0.000028, -0.000045, 0.000043, -0.000041, -0.000007, 0.000016, -0.000014, 0.000053, -0.000068, 0.000031, -0.000006, -0.000011, 0.000024, -0.000034, 0.000103, -0.000573, 0.002113, -0.007095, -0.005515, 0.001524, -0.000395, 0.000042, 0.000044, -0.000066, 0.000053, 0.000003, -0.000012, -0.000026, 0.000005, -0.000009, 0.000030, -0.000011, -0.000006, 0.000017, -0.000029, 0.000011, -0.000012, Not a wave 0.000058, -0.000086, 0.000086, -0.000100, 0.000080, -0.000081, 0.000080, -0.000024, -0.000020, 0.000003, 0.000002, -0.000024, 0.000037, 0.000004, -0.000029, -0.000028, 0.000034, -0.000021, 0.000023, 0.000021, -0.000065, 0.000034, -0.000032, 0.000006, 0.000057, -0.000076, 0.000071, -0.000083, 0.000048, -0.000025, -0.000016, 0.000056, -0.000032, 0.000001, -0.000023, -0.000015, 0.000049, -0.000035, 0.000020, -0.000028, 0.000031, -0.000041, 0.000012, 0.000017, -0.000011, -0.000009, 0.000013, -0.000023, 0.000025, -0.000027, 0.000054, -0.000072, 0.000056, -0.000059, 0.000037, -0.000049, 0.000046, 0.000026, -0.000058, 0.000052, -0.000059, -0.000016, 0.000070, -0.000043, 0.000019, 0.000002, -0.000051, 0.000054, -0.000063, 0.000065, -0.000055, 0.000051, -0.000019, -0.000032, 0.000012, -0.000020, 0.000056, -0.000056, 0.000013, 0.000026, -0.000096, 0.000135, -0.000137, 0.000134, -0.000101, -0.000007, 0.000073, -0.000087, 0.000082, -0.000024, -0.000035, 0.000010, -0.000027, 0.000045, -0.000025, 0.000014, Parsed Wav-0.000045, -0.000004, 0.000012, -0.000044, 0.000067, -0.000007, -0.000044, 0.000044, -0.000053, 0.000038, -0.000052, 0.000043, 0.000008, -0.000029, 0.000001, -0.000015, 0.000014, -0.000016, 0.000024, -0.000039, 0.000053, -0.000081, 0.000070, -0.000037, 0.000013, 0.000001, -0.000035, 0.000045, -0.000053, 0.000035, 0.000015, -0.000049, 0.000048, -0.000068, 0.000060, -0.000040, 0.000010, 0.000030, -0.000077, 0.000093, -0.000121, 0.000088, -0.000029, 0.000018, 0.000016, -0.000075, 0.000041, -0.000043, 0.000069, -0.000026, 0.000005, -0.000006, -0.000049, 0.000016, 0.000031, -0.000043, 0.000059, -0.000035, 0.000000, -0.000051, 0.000057, -0.000026, 0.000025, -0.000003, -0.000036, 0.000026, -0.000033, 0.000030, -0.000015, 0.000014, -0.000019, -0.000012, -0.000014, 0.000063, -0.000062, 0.000036, -0.000008, -0.000050, 0.000010, 0.000155, -0.000604, 0.002189, -0.007314]
filtered_wav = [-0.000013, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000003, 0.000014, -0.000034, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000003, 0.000014, -0.000034, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000010, 0.000006, -0.000004, 0.000016, -0.000032, 0.000011, 0.000006, -0.000002, 0.000012]
# 读取编码后的二进制文件
# file_path = 'optimized_huffman_data.bin'
# file_path = "C:/Users/think/Desktop/C_Compression/Compression/C_Compress_data.bin"
# file_path = 'STM32_Compress_data_1.bin'
file_path = 'messages.db-x-messages-443-compressed.bin'
# file_path = 'test_data_1_1_1_1.bin'
# file_path_py = 'STM32_Compress_data_1.bin'
# file_path_py = 'optimized_huffman_data.bin'
# file_path_py = 'optimized_huffman_data_1.bin'
# huffman_codes_py, centers_py, encoded_data_py, repeat_counts_py, encoding_flags_py = decode_huffman_data_py(file_path_py)
card_number, start_timestamp, end_timestamp, huffman_codes, centers, encoded_data, repeat_counts, encoding_flags = decode_huffman_data(file_path)
print("读取二进制文件完成")
pprint(huffman_codes)
pprint(repeat_counts)
# print(f"card_number:{card_number}")
# print(f"start_timestamp:{start_timestamp}")
# print(f"end_timestamp:{end_timestamp}")

# huffman解码
decoded_d1 = decode_huffman(encoded_data['d1'], huffman_codes['d1'])
decoded_d2 = decode_huffman(encoded_data['d2'], huffman_codes['d2'])
decoded_d3 = decode_huffman(encoded_data['d3'], huffman_codes['d3'])
decoded_c3 = decode_huffman(encoded_data['c3'], huffman_codes['c3'])

print("hufmman解码完成")
# print(len(decoded_d1))
# print(len(decoded_d2))
# print(len(decoded_d3))
# print(len(decoded_c3))

# 需要根据量化级别做对应更改
sym_d1 = run_length_decode(decoded_d1, repeat_counts['d1'], quantization_levels[0])
sym_d2 = run_length_decode(decoded_d2, repeat_counts['d2'], quantization_levels[1])
sym_d3 = run_length_decode(decoded_d3, repeat_counts['d3'], quantization_levels[2])
sym_c3 = run_length_decode(decoded_c3, repeat_counts['c3'], quantization_levels[3])

print("游程解码完成")
# print(len(sym_d1))
# print(len(sym_d2))
# print(len(sym_d3))
# print(len(sym_c3))

# print(repeat_counts['d1'])
# print(repeat_counts['d2'])
# print(repeat_counts['d3'])
# print(repeat_counts['c3'])

# 重构子带系数

reconstructed_d1 = reconstruct_subband(sym_d1, centers['d1'])
reconstructed_d2 = reconstruct_subband(sym_d2, centers['d2'])
reconstructed_d3 = reconstruct_subband(sym_d3, centers['d3'])
reconstructed_c3 = reconstruct_subband(sym_c3, centers['c3'])
# print(f"d1_length:{len(reconstructed_d1)}")
# print(f"d2_length:{len(reconstructed_d2)}")
# print(f"d3_length:{len(reconstructed_d3)}")
# print(f"c3_length:{len(reconstructed_c3)}")
# 逆小波变换
coeffs = (reconstructed_c3, reconstructed_d3, reconstructed_d2, reconstructed_d1)

reconstructed_wav = pywt.waverec(coeffs, 'coif5')

# # 计算评价指标
nmse = np.sum(np.square(filtered_wav - reconstructed_wav)) / np.sum(np.square(filtered_wav))
nrmse = np.sqrt(np.mean(np.square(filtered_wav - reconstructed_wav))) / (np.amax(filtered_wav) - np.amin(filtered_wav))
snr = -10 * np.log10(nmse)
print(f'NMSE: {nmse}, NRMSE: {nrmse}, SNR: {snr}')

# nmse = np.sum(np.square(reconstructed_wav_py - reconstructed_wav)) / np.sum(np.square(reconstructed_wav_py))
# nrmse = np.sqrt(np.mean(np.square(reconstructed_wav_py - reconstructed_wav))) / (np.amax(reconstructed_wav_py) - np.amin(reconstructed_wav_py))
# snr = -10 * np.log10(nmse)
# print(f'NMSE: {nmse}, NRMSE: {nrmse}, SNR: {snr}')

# 计算平均值
absolute_values0 = np.abs(filtered_wav)
mean_absolute_value0 = np.mean(absolute_values0)
print(f"filtered_wav的绝对值的平均值：{mean_absolute_value0}")

# 计算差值
difference = filtered_wav - reconstructed_wav
absolute_values1 = np.abs(difference)
mean_absolute_value1 = np.mean(absolute_values1)
print(f"difference的绝对值的平均值：{mean_absolute_value1}")

# difference = reconstructed_wav_py - reconstructed_wav
# absolute_values1 = np.abs(difference)
# mean_absolute_value1 = np.mean(absolute_values1)
# print(f"difference的绝对值的平均值：{mean_absolute_value1}")

# 生成时间轴
t = np.linspace(0, 60, reconstructed_wav.shape[-1])

# 绘制原始波形和压缩波形的图形
plt.figure(figsize=(14, 10))

# 绘制原始波形
plt.subplot(2, 1, 1)
plt.plot(t, filtered_wav, 'k', lw=1.2, label='Original Signal')
# plt.plot(t, reconstructed_wav_py, 'k', lw=1.2, label='Python Compressed Signal')
plt.plot(t, reconstructed_wav, 'r', lw=1.2, label='STM32 Compressed Signal')
plt.xticks(fontsize=16)
plt.yticks(fontsize=16)
plt.xlabel('Time (s)', fontsize=18)
plt.ylabel('Amplitude', fontsize=18)
plt.legend(fontsize=14)
plt.title('Signals')
# plt.ylim(-7, 7)  # 固定纵坐标范围

# 绘制波形差值
plt.subplot(2, 1, 2)
plt.plot(t, difference, 'b', lw=1.2, label='Difference')
plt.xticks(fontsize=16)
plt.yticks(fontsize=16)
plt.xlabel('Time (s)', fontsize=18)
plt.ylabel('Difference', fontsize=18)
plt.title('Difference between Original and STM32 Compressed Signal')
# plt.title('Difference between Python and STM32 Compressed Signal')
plt.legend(fontsize=14)
# plt.ylim(-3, 3)  # 固定纵坐标范围
plt.tight_layout()
plt.show()