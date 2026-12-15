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
        global epubs
        epubs = filedialog.askopenfilename(title="電子書籍(ePub)ファイル選択", initialdir=os.path.expanduser("~"), multiple=True, filetypes=[("電子書籍(ePub)", ".epub")])
        epub_string_var.set(" ".join(epubs))
    except Exception as exception:
        messagebox.showerror(exception.__class__.__name__, str(exception))
        raise

epub_select_button = tkinter.Button(root, text="電子書籍(ePub)ファイル選択", command=select_epub)
epub_select_button.place(x=10, y=10)

message_string_var = tkinter.StringVar()
message_string_var.set("")

message_label = tkinter.Label(root, textvariable=message_string_var)
message_label.place(x=10, y=120)

current_epub_string_var = tkinter.StringVar()
current_epub_string_var.set("")

current_epub_label = tkinter.Label(root, textvariable=current_epub_string_var)
current_epub_label.place(x=10, y=160)

current_xhtml_string_var = tkinter.StringVar()
current_xhtml_string_var.set("")

current_xhtml_label = tkinter.Label(root, textvariable=current_xhtml_string_var)
current_xhtml_label.place(x=10, y=200)

current_line_string_var = tkinter.StringVar()
current_line_string_var.set("")

current_line_label = tkinter.Label(root, textvariable=current_line_string_var)
current_line_label.place(x=10, y=240)

# 電子書籍(ePub)内XHTMLチェックボタンが押された時の処理
def validate_epub_xhtml():
    current_epub = ""
    current_xhtml = ""
    try:

        if len(epubs) == 0:
            message_string_var.set("NG: 電子書籍(ePub)ファイルを選択してください。")
            current_epub_string_var.set("")
            current_xhtml_string_var.set("")
            current_line_string_var.set("")
            return

        for epub in epubs:
            current_epub = epub

            if os.path.exists(epub) == False:
                message_string_var.set("NG: 電子書籍(ePub)ファイルを選択し直してください。")
                current_epub_string_var.set(current_epub)
                current_xhtml_string_var.set("")
                current_line_string_var.set("")
                return

        xsd = ""
        with open(os.path.join(os.getcwd(), "epub-xhtml5.xsd"), "r", encoding="utf-8") as file:
            xsd = file.read().encode("utf-8")

        parser = etree.XMLParser(schema = etree.XMLSchema(etree.XML(xsd)))

        for epub in epubs:
            current_epub = epub

            # .epubファイルを展開
            # zip展開
            with zipfile.ZipFile(epub) as zip_file:
                for file_name in zip_file.namelist():
                    if re.match("^.+\\.[xX][hH][tT][mM][lL]$", file_name):
                        current_xhtml = file_name

                        with zip_file.open(file_name) as file:
                            xhtml_bytes = file.read()
                            xhtml = xhtml_bytes.decode("utf-8")

                            # JavaScriptコードを削除
                            # CSSを削除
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
                                    current_epub_string_var.set(current_epub)
                                    current_xhtml_string_var.set(current_xhtml)
                                    current_line_string_var.set(line)
                                    return
                                elif re.search('"', line):
                                    message_string_var.set('NG: "がHTMLエスケープされていません。')
                                    current_epub_string_var.set(current_epub)
                                    current_xhtml_string_var.set(current_xhtml)
                                    current_line_string_var.set(line)
                                    return
                                elif re.search("<", line):
                                    message_string_var.set("NG: <がHTMLエスケープされていません。")
                                    current_epub_string_var.set(current_epub)
                                    current_xhtml_string_var.set(current_xhtml)
                                    current_line_string_var.set(line)
                                    return
                                elif re.search(">", line):
                                    message_string_var.set("NG: >がHTMLエスケープされていません。")
                                    current_epub_string_var.set(current_epub)
                                    current_xhtml_string_var.set(current_xhtml)
                                    current_line_string_var.set(line)
                                    return
                                elif re.search("&[^#aqgl]", line):
                                    message_string_var.set("NG: &がHTMLエスケープされていません。")
                                    current_epub_string_var.set(current_epub)
                                    current_xhtml_string_var.set(current_xhtml)
                                    current_line_string_var.set(line)
                                    return

        message_string_var.set("Maybe OK: 電子書籍(ePub)内のXHTMLにエラーは無いようです。")
        current_epub_string_var.set("")
        current_xhtml_string_var.set("")
        current_line_string_var.set("")

    except Exception as exception:
        message_string_var.set("NG: " + str(exception))
        current_epub_string_var.set(current_epub)
        current_xhtml_string_var.set(current_xhtml)
        current_line_string_var.set("")

validate_epub_xhtml_button = tkinter.Button(root, text="電子書籍(ePub)内XHTMLチェック", command=validate_epub_xhtml)
validate_epub_xhtml_button.place(x=10, y=80)

root.mainloop()
