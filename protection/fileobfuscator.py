import ast
from pathlib import Path

from protection.replacer import CodeChanger
from protection.flowchanger import FlowChanger
from protection.renamer import Renamer
from protection.proxy import ProxyChanger

class Obfuscator:
    def readSource(self, filepath):

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                source = file.read()
            return source
        except FileNotFoundError:
            raise ValueError("The file does not exist: " + str(filepath))
        except IsADirectoryError:
            raise ValueError("This is a folder, not a file: " + str(filepath))
        except PermissionError:
            raise ValueError("python cannot read this file (no permission).")
        except UnicodeDecodeError:
            raise ValueError("The file is not in UTF-8 text format.")

    def obfuscateFile(self, filepath, hideStrings=True, hideFlow=False,
                      hideNames=True, hideProxy=True):

        filepath = Path(filepath)
        source = self.readSource(filepath)
        tree = ast.parse(source)

        if hideNames:
            tree = Renamer().change(tree)
        if hideProxy:
            tree = ProxyChanger().change(tree)
        if hideFlow:
            tree = FlowChanger().visit(tree)
        if hideStrings:
            tree = CodeChanger().visit(tree)

        ast.fix_missing_locations(tree)
        newSource = ast.unparse(tree) + "\n"

        if hideStrings:
            newSource = "import base64\n\n" + newSource

        return newSource

    def saveFile(self, filepath, hideStrings=True, hideFlow=False,
                 hideNames=True, hideProxy=True):

        filepath = Path(filepath)
        outputPath = filepath.with_name(filepath.stem + "obfuscated.py")

        try:
            code = self.obfuscateFile(filepath, hideStrings, hideFlow,
                                      hideNames, hideProxy)
            with open(outputPath, "w", encoding="utf-8") as file:
                file.write(code)
            return outputPath
        except OSError as error:
            raise ValueError("Could not save the output file: " + str(error))
