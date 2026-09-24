import ast
from pathlib import Path

from protection.replacer import CodeChanger
from protection.flowchanger import FlowChanger
from protection.renamer import Renamer
from protection.proxy import ProxyChanger

class Obfuscator:
    def obfuscateFile(self, filepath, hideStrings=True, hideFlow=True,
                      hideNames=True, hideProxy=True):

        filepath = Path(filepath)

        with open(filepath, "r", encoding="utf-8") as f:
            source = f.read()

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

        code = self.obfuscateFile(filepath, hideStrings, hideFlow,
                                  hideNames, hideProxy)
        with open(outputPath, "w", encoding="utf-8") as f:
            f.write(code)

        return outputPath
