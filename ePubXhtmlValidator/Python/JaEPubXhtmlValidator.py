from lxml import etree
import tkinter
from tkinter import filedialog
from tkinter import messagebox
import os
import re
import zipfile


root = tkinter.Tk()
root.geometry("800x300")
root.title("電子書籍(ePub)内XHTMLチェッカー")

epub_string_var = tkinter.StringVar()
epub_string_var.set("")

epub_label = tkinter.Label(root, textvariable=epub_string_var)
epub_label.place(x=10, y=40)

# 電子書籍(ePub)ファイル選択ボタンが押された時の処理
def select_epub():
    try:
        epub_string_var.set(filedialog.askopenfilename(title="電子書籍(ePub)ファイル選択", multiple=False, filetypes=[("ePub", ".epub")], initialdir=os.path.expanduser("~")))
    except Exception as exception:
        messagebox.showerror(exception.__class__.__name__, str(exception))
        raise

epub_select_button = tkinter.Button(root, text="電子書籍(ePub)ファイル選択", command=select_epub)
epub_select_button.place(x=10, y=10)

message_string_var = tkinter.StringVar()
message_string_var.set("")

message_label = tkinter.Label(root, textvariable=message_string_var)
message_label.place(x=10, y=120)

# 電子書籍(ePub)内XHTMLチェックボタンが押された時の処理
def validate_epub_xhtml():
    xhtml_file_name = ""
    try:
        epub = epub_string_var.get()

        if epub == "":
            message_string_var.set("電子書籍(ePub)ファイルを選択してください。")
            return
        if os.path.exists(epub) == False:
            message_string_var.set("電子書籍(ePub)ファイルを選択し直してください。")
            return

        xsd = ""
        with open(os.path.join(os.getcwd(), "epub-xhtml5.xsd"), "r", encoding="utf-8") as file:
            xsd = file.read().encode("utf-8")

        parser = etree.XMLParser(schema = etree.XMLSchema(etree.XML(xsd)))

        # .epubファイルを展開
        # zip展開
        with zipfile.ZipFile(epub) as zip_file:
            for file_name in zip_file.namelist():
                if re.match("^.+\\.[xX][hH][tT][mM][lL]$", file_name):
                    xhtml_file_name = file_name
                    with zip_file.open(file_name) as file:
                        xhtml_bytes = file.read()
                        xhtml = xhtml_bytes.decode("utf-8")

                        # print(xhtml)

                        # JavaScriptコードを削除
                        xhtml = re.sub("(<script[^>]*>).+(</script>)", "\\1\\2", xhtml, flags=re.DOTALL)

                        # CSSを削除
                        xhtml = re.sub("(<style[^>]*>).+(</style>)", "\\1\\2", xhtml, flags=re.DOTALL)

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
                        # CSSを削除
                        text = re.sub("<style[^>]*>.+</style>", "", text, flags=re.DOTALL)
                        #
                        # JavaScriptコードを削除
                        text = re.sub("<script[^>]*>.+</script>", "", text, flags=re.DOTALL)
                        #
                        # svgタグとSVGを削除
                        text = re.sub("<svg[^>]*>.+</svg>", "", text, flags=re.DOTALL)
                        #
                        # mathタグとMathMLを削除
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

                        line_number = 0

                        for line in lines:

                            line_number = line_number + 1

                            if re.search("'", line):
                                message_string_var.set(xhtml_file_name + ": " + str(line_number) + "行目: HTMLエスケープされていません。: ': " + line)
                                # print(line)
                                return
                            elif re.search('"', line):
                                message_string_var.set(xhtml_file_name + ': ' + str(line_number) + '行目: HTMLエスケープされていません。: ": ' + line)
                                # print(line)
                                return
                            elif re.search("<", line):
                                message_string_var.set(xhtml_file_name + ": " + str(line_number) + "行目: HTMLエスケープされていません。: <: " + line)
                                # print(line)
                                return
                            elif re.search(">", line):
                                message_string_var.set(xhtml_file_name + ": " + str(line_number) + "行目: HTMLエスケープされていません。: >: " + line)
                                # print(line)
                                return
                            elif re.search("&[^#aqgl]", line):
                                message_string_var.set(xhtml_file_name + ": " + str(line_number) + "行目: HTMLエスケープされていません。: &: " + line)
                                # print(line)
                                return

        message_string_var.set(epub + "内のXHTMLにエラーは無いようです。")

    except Exception as exception:
        message_string_var.set(xhtml_file_name + ": " + str(exception))

validate_epub_xhtml_button = tkinter.Button(root, text="電子書籍(ePub)内XHTMLチェック", command=validate_epub_xhtml)
validate_epub_xhtml_button.place(x=10, y=80)

root.mainloop()
