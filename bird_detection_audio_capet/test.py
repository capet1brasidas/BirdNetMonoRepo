import os

from birdnet_analyzer.analyze import analyze

if __name__ == "__main__":
    # 指定测试音频文件的路径
    audio_path = os.path.join(os.path.dirname(__file__), "Podiceps_cristatus_Great_Crested_Greb.wav")
    audio_path = os.path.join(os.path.dirname(__file__),
                              "Corcorax_melanorhamphos_White-winged_Chough.wav")
    # audio_path = os.path.join(os.path.dirname(__file__),
    #                           "boobook_Southerh.wav")
    # audio_path = os.path.join(os.path.dirname(__file__),
    #                           "Rainbow_Lorikeet.wav")
    audio_path = os.path.join(os.path.dirname(__file__),"Corvus_brachyrhynchos_American_Crow.wav")

    # 调用 analyze_file 并打印返回的最可能鸟种
    result = analyze(input = audio_path, output = "/tmp")
    print(f"Detected species: {result}")