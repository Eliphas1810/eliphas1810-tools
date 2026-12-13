from lxml import etree
import tkinter
from tkinter import filedialog
from tkinter import messagebox
import os
import re
import zipfile


root = tkinter.Tk()
root.geometry("800x300")
root.title("XMLチェッカー")

xml_string_var = tkinter.StringVar()
xml_string_var.set("")

xml_label = tkinter.Label(root, textvariable=xml_string_var)
xml_label.place(x=10, y=40)

# XMLファイル選択ボタンが押された時の処理
def select_epub():
    try:
        xml_string_var.set(filedialog.askopenfilename(title="XMLファイル選択", multiple=False, filetypes=[("File", ".*")], initialdir=os.path.expanduser("~")))
    except Exception as exception:
        messagebox.showerror(exception.__class__.__name__, str(exception))
        raise

xml_select_button = tkinter.Button(root, text="XMLファイル選択", command=select_epub)
xml_select_button.place(x=10, y=10)

message_string_var = tkinter.StringVar()
message_string_var.set("")

message_label = tkinter.Label(root, textvariable=message_string_var)
message_label.place(x=10, y=120)

# XMLチェックボタンが押された時の処理
def validate_xml():
    xml_file_path = ""
    try:
        xml_file_path = xml_string_var.get()

        if xml_file_path == "":
            message_string_var.set("XMLファイルを選択してください。")
            return
        if os.path.exists(xml_file_path) == False:
            message_string_var.set("XMLファイルを選択し直してください。")
            return

        xsd = ""
        with open(os.path.join(os.getcwd(), "xhtml5.xsd"), "r", encoding="utf-8") as file:
            xsd = file.read().encode("utf-8")

        # print(xsd)

        parser = etree.XMLParser(schema = etree.XMLSchema(etree.XML(xsd)))

        with open(xml_file_path, "rb") as file:
            xml_bytes = file.read()
            xml = xml_bytes.decode("utf-8")

            # print(xml)

            # JavaScriptコードを削除
            xml = re.sub("(<script[^>]*>).+(</script>)", "\\1\\2", xml, flags=re.DOTALL)

            # CSSを削除
            xml = re.sub("(<style[^>]*>).+(</style>)", "\\1\\2", xml, flags=re.DOTALL)

            logic_attributes = [
                "multiple",
                "checked",
                "disabled",
                "readonly",
                "required",
                "inert",
                "popover",
                "open",
                "shadowrootclonable",
                "shadowrootcustomelementregistry",
                "shadowrootdelegatesfocus",
                "shadowrootreferencetarget",
                "shadowrootserializable",
                "headingreset",
                "compact",
                "reversed",
                "attributionsrc",
                "autoplay",
                "controls",
                "loop",
                "muted",
                "ismap",
                "disablepictureinpicture",
                "disableremoteplayback",
                "playsinline",
                "browsingtopics",
                "declare",
                "async",
                "defer",
                "nomodule",
                "autofocus",
                "formnovalidate",
                "novalidate"
            ]
            for logic_attribute in logic_attributes:
                xml = re.sub(" (" + logic_attribute + ")([ \\t\\r\\n>])", ' \\1="\\1"\\2', xml, flags=re.DOTALL)

            # print(xml)

            root = etree.fromstring(xml.encode("utf-8"), parser)

            # text = "".join(root.itertext()) # XMLアンエスケープした文字が返されてしまいます。

            text = xml

            # XML宣言文を削除
            text = re.sub("<\\?xml[^>]*>", "", text, flags=re.DOTALL)
            #
            # 宣言文を削除
            text = re.sub("<![a-zA-Z][^>]*>", "", text, flags=re.DOTALL)
            #
            # CSSを削除
            text = re.sub("<style[^>]*>.+</style>", "", text, flags=re.DOTALL)
            #
            # JavaScriptコードを削除
            text = re.sub("<script[^>]*>.+</script>", "", text, flags=re.DOTALL)
            #
            # SVGを削除
            text = re.sub("<svg[^>]*>.+</svg>", "", text, flags=re.DOTALL)
            #
            # MathMLを削除
            text = re.sub("<math[^>]*>.+</math>", "", text, flags=re.DOTALL)
            #
            # タグを削除
            #
            # 開始タグを削除
            text = re.sub("<[a-zA-Z][^>]*>", "", text, flags=re.DOTALL)
            # 終了タグを削除
            text = re.sub("</[a-zA-Z][^>]*>", "", text, flags=re.DOTALL)
            #
            # コメントを削除
            text = re.sub("<!--.+-->", "", text, flags=re.DOTALL)

            # print(text)

            lines = text.splitlines()

            for line in lines:

                if re.search("'", line):
                    message_string_var.set(xml_file_path + ": HTMLエスケープされていません。: ': " + line)
                    # print(line)
                    return
                elif re.search('"', line):
                    message_string_var.set(xml_file_path + ': HTMLエスケープされていません。: ": ' + line)
                    # print(line)
                    return
                elif re.search("<", line):
                    message_string_var.set(xml_file_path + ": HTMLエスケープされていません。: <: " + line)
                    # print(line)
                    return
                elif re.search(">", line):
                    message_string_var.set(xml_file_path + ": HTMLエスケープされていません。: >: " + line)
                    # print(line)
                    return
                elif re.search("&[^#aqgl]", line):
                    message_string_var.set(xml_file_path + ": HTMLエスケープされていません。: &: " + line)
                    # print(line)
                    return

        message_string_var.set(xml_file_path + "にエラーは無いようです。")

    except Exception as exception:
        message_string_var.set(xml_file_path + ": " + str(exception))

validate_xml_button = tkinter.Button(root, text="XMLチェック", command=validate_xml)
validate_xml_button.place(x=10, y=80)

root.mainloop()
