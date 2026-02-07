def save_printed_uint8_array_to_binary(printed_string, output_file):
    try:
        # 直接将十六进制字符串转换为字节对象
        binary_data = bytes.fromhex(printed_string)

        # 保存为二进制文件
        with open(output_file, 'wb') as file:
            file.write(binary_data)

        print(f"数据已成功保存到 {output_file}")
    except ValueError:
        print("输入的字符串不是有效的十六进制字符串。")
    except Exception as e:
        print(f"发生错误: {e}")

if __name__ == "__main__":
    # 你提供的无分隔符的 uint8_t 数组内容
    printed_string = "04FFB9D8AAF136683C04007602767CB92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92E4B92FC3B0C0491323EB84139D9AF040032013CF1E8F47A3D1E8F47A3D1E8F47A3D1E8F47A3D1E8F47A3D1E8F47A3D1E8F47A3D1E8F58ED478004DE1AC5A5FD3189B50400A200FE7CFFE63C78F0C61E3C78F1878F1E3FEC93BF36C00487AA09318B34682C05014900310030C61CA2AB8500"
    # printed_string = "04bd3449bbcf3ed0c004004a0296e76c93b276c91d4fee656fd0c911090effff993c41e248fefd3d27efb7fcf3931b7ff08d9e3ff40f7efc00cdefe0ed1a4889ef91fb247722406a6be9249f73e476f8912249000ffb4004793149b39c37b1b804003e01f4923f48c3b7913d23ff480ffdfff6fff9db7ccee107bf469016e7c469dbe41dffb9e810769b48fc04ad2442ab4eb047310400a700b009605b1b090ca26789366c05374889a0179148de046b3de43df93ca93e0400a200967fcab3fe5083180c103001110c047c8c41388e00"
    output_file = 'test_data_1_1_1_1.bin'
    save_printed_uint8_array_to_binary(printed_string, output_file)
    