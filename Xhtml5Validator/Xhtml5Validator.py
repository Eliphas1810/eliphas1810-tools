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
        xhtml_string_var.set(filedialog.askopenfilename(title="XHTMLファイル選択", multiple=False, filetypes=[("XHTML", ".*")], initialdir=os.path.expanduser("~")))
    except Exception as exception:
        messagebox.showerror(exception.__class__.__name__, str(exception))
        raise

xhtml_select_button = tkinter.Button(root, text="XHTMLファイル選択", command=select_epub)
xhtml_select_button.place(x=10, y=10)

message_string_var = tkinter.StringVar()
message_string_var.set("")

message_label = tkinter.Label(root, textvariable=message_string_var)
message_label.place(x=10, y=120)

# XHTMLチェックボタンが押された時の処理
def validate_xhtml():
    xhtml_file_path = ""
    try:
        xhtml_file_path = xhtml_string_var.get()

        if xhtml_file_path == "":
            message_string_var.set("XHTMLファイルを選択してください。")
            return
        if os.path.exists(xhtml_file_path) == False:
            message_string_var.set("XHTMLファイルを選択し直してください。")
            return

        xsd = ""
        with open(os.path.join(os.getcwd(), "xhtml5.xsd"), "r", encoding="utf-8") as file:
            xsd = file.read().encode("utf-8")

        # print(xsd)

        parser = etree.XMLParser(schema = etree.XMLSchema(etree.XML(xsd)))

        with open(xhtml_file_path, "rb") as file:
            xhtml_bytes = file.read()
            xhtml = xhtml_bytes.decode("utf-8")

            # print(xhtml)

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

            # print(xhtml)

            root = etree.fromstring(xhtml.encode("utf-8"), parser)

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

            # print(text)

            lines = text.splitlines()

            for line in lines:

                if re.search("'", line):
                    message_string_var.set(xhtml_file_path + ": HTMLエスケープされていません。: ': " + line)
                    # print(line)
                    return
                elif re.search('"', line):
                    message_string_var.set(xhtml_file_path + ': HTMLエスケープされていません。: ": ' + line)
                    # print(line)
                    return
                elif re.search("<", line):
                    message_string_var.set(xhtml_file_path + ": HTMLエスケープされていません。: <: " + line)
                    # print(line)
                    return
                elif re.search(">", line):
                    message_string_var.set(xhtml_file_path + ": HTMLエスケープされていません。: >: " + line)
                    # print(line)
                    return
                elif re.search("&[^#aqgl]", line):
                    message_string_var.set(xhtml_file_path + ": HTMLエスケープされていません。: &: " + line)
                    # print(line)
                    return

        message_string_var.set(xhtml_file_path + "にエラーは無いようです。")

    except Exception as exception:
        message_string_var.set(xhtml_file_path + ": " + str(exception))

validate_xhtml_button = tkinter.Button(root, text="XHTMLチェック", command=validate_xhtml)
validate_xhtml_button.place(x=10, y=80)

root.mainloop()
