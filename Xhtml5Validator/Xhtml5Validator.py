from lxml import etree
import tkinter
from tkinter import filedialog
from tkinter import messagebox
import os
import re
import zipfile


root = tkinter.Tk()
root.geometry("800x300")
root.title("XHTML5チェッカー")

xhtml_string_var = tkinter.StringVar()
xhtml_string_var.set("")

xhtml_label = tkinter.Label(root, textvariable=xhtml_string_var)
xhtml_label.place(x=10, y=40)

# XHTMLファイル選択ボタンが押された時の処理
def select_epub():
    try:
        global xhtml_file_paths
        xhtml_file_paths = filedialog.askopenfilename(title="XHTMLファイル選択", multiple=True, filetypes=[("全ての種類のファイル", "*")], initialdir=os.path.expanduser("~"))
        xhtml_string_var.set(" ".join(xhtml_file_paths))
    except Exception as exception:
        messagebox.showerror(exception.__class__.__name__, str(exception))
        raise

xhtml_select_button = tkinter.Button(root, text="XHTMLファイル選択", command=select_epub)
xhtml_select_button.place(x=10, y=10)

message_string_var = tkinter.StringVar()
message_string_var.set("")

message_label = tkinter.Label(root, textvariable=message_string_var)
message_label.place(x=10, y=120)

current_xhtml_string_var = tkinter.StringVar()
current_xhtml_string_var.set("")

current_xhtml_label = tkinter.Label(root, textvariable=current_xhtml_string_var)
current_xhtml_label.place(x=10, y=160)

current_line_string_var = tkinter.StringVar()
current_line_string_var.set("")

current_line_label = tkinter.Label(root, textvariable=current_line_string_var)
current_line_label.place(x=10, y=200)

# XHTMLチェックボタンが押された時の処理
def validate_xhtml():
    current_xhtml_file_path = ""
    try:
        if len(xhtml_file_paths) == 0:
            message_string_var.set("NG: XHTMLファイルを選択してください。")
            current_xhtml_string_var.set("")
            current_line_string_var.set("")
            return

        for xhtml_file_path in xhtml_file_paths:
            current_xhtml_file_path = xhtml_file_path

            if os.path.exists(xhtml_file_path) == False:
                message_string_var.set("NG: XHTMLファイルを選択し直してください。")
                current_xhtml_string_var.set(current_xhtml_file_path)
                current_line_string_var.set("")
                return

        xsd = ""
        with open(os.path.join(os.getcwd(), "xhtml5.xsd"), "r", encoding="utf-8") as file:
            xsd = file.read().encode("utf-8")

        parser = etree.XMLParser(schema = etree.XMLSchema(etree.XML(xsd)))

        for xhtml_file_path in xhtml_file_paths:
            current_xhtml_file_path = xhtml_file_path

            with open(xhtml_file_path, "rb") as file:
                xhtml_bytes = file.read()
                xhtml = xhtml_bytes.decode("utf-8")

                # JavaScriptコードを削除
                # CSSコードを削除
                # SVGを削除
                # MathMLを削除
                #
                delete_content_tags = [
                    "script",
                    "style",
                    "svg",
                    "math"
                ]
                for delete_content_tag in delete_content_tags:
                    xhtml = re.sub("(<" + delete_content_tag + "[^>]*>).+(</" + delete_content_tag + ">)", "\\1\\2", xhtml, flags=re.DOTALL)

                # 論理属性をXML形式に置換
                #
                # ただし、英文の英単語を誤置換
                #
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
                    xhtml = re.sub(" (" + logic_attribute + ")([ \\t\\r\\n>])", ' \\1="\\1"\\2', xhtml, flags=re.DOTALL)

                root = etree.fromstring(xhtml.encode("utf-8"), parser)

                # 論理属性のXML形式への置換による英文の英単語を誤置換を復元し直し
                #
                for logic_attribute in logic_attributes:
                    xhtml = re.sub(' (' + logic_attribute + ')="' + logic_attribute + '"([ \\t\\r\\n>])', ' \\1\\2', xhtml, flags=re.DOTALL)

                # text = "".join(root.itertext()) # XMLアンエスケープした文字が返されてしまいます。

                text = xhtml

                # XML宣言文を削除
                text = re.sub("<\\?xml[^>]*>", "", text, flags=re.DOTALL)
                #
                # 宣言文を削除
                text = re.sub("<![a-zA-Z][^>]*>", "", text, flags=re.DOTALL)
                #
                # コメントを削除
                text = re.sub("<!--.+-->", "", text, flags=re.DOTALL)
                #
                # タグを削除
                #
                # 開始タグを削除
                text = re.sub("<[a-zA-Z][^>]*>", "", text, flags=re.DOTALL)
                # 終了タグを削除
                text = re.sub("</[a-zA-Z][^>]*>", "", text, flags=re.DOTALL)

                lines = text.splitlines()

                for line in lines:

                    if re.search("'", line):
                        message_string_var.set("NG: 'がHTMLエスケープされていません。")
                        current_xhtml_string_var.set(current_xhtml_file_path)
                        current_line_string_var.set(line)
                        return
                    elif re.search('"', line):
                        message_string_var.set('NG: "がHTMLエスケープされていません。')
                        current_xhtml_string_var.set(current_xhtml_file_path)
                        current_line_string_var.set(line)
                        return
                    elif re.search("<", line):
                        message_string_var.set("NG: <がHTMLエスケープされていません。")
                        current_xhtml_string_var.set(current_xhtml_file_path)
                        current_line_string_var.set(line)
                        return
                    elif re.search(">", line):
                        message_string_var.set("NG: >がHTMLエスケープされていません。")
                        current_xhtml_string_var.set(current_xhtml_file_path)
                        current_line_string_var.set(line)
                        return
                    elif re.search("&[^#aqgl]", line):
                        message_string_var.set("NG: &がHTMLエスケープされていません。")
                        current_xhtml_string_var.set(current_xhtml_file_path)
                        current_line_string_var.set(line)
                        return

        message_string_var.set("Maybe OK: 選択中のXHTMLファイルにエラーは無いようです。")
        current_xhtml_string_var.set("")
        current_line_string_var.set("")

    except Exception as exception:
        message_string_var.set("NG: " + str(exception))
        current_xhtml_string_var.set(current_xhtml_file_path)
        current_line_string_var.set("")


validate_xhtml_button = tkinter.Button(root, text="XHTMLチェック", command=validate_xhtml)
validate_xhtml_button.place(x=10, y=80)

root.mainloop()
