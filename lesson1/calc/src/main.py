from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class CalculatorApp(ft.Container):

    def init(self):
        self.reset()

        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        self.result = ft.Text(
            value="0",
            size=20,
            color=ft.Colors.WHITE
        )

        # 科学計算モード
        self.science = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        ExtraActionButton(
                            content="sin", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="cos", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="tan", on_click=self.button_clicked
                        ),
                    ]
                ),
                ft.Row(
                    controls=[
                        ExtraActionButton(
                            content="√", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="x²", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="log", on_click=self.button_clicked
                        ),
                    ]
                ),
            ]
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),

                ft.Button(
                    content="科学計算モード",
                    on_click=self.change_mode
                ),

                self.science,

                ft.Row(
                    controls=[
                        ExtraActionButton(
                            content="AC", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="+/-", on_click=self.button_clicked
                        ),
                        ExtraActionButton(
                            content="%", on_click=self.button_clicked
                        ),
                        ActionButton(
                            content="/", on_click=self.button_clicked
                        ),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),

                ft.Row(
                    controls=[
                        DigitButton(
                            content="0",
                            expand=2,
                            on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    # モードの切り替え
    def change_mode(self, e):
        self.science.visible = not self.science.visible

        if self.science.visible:
            e.control.content = "通常モード"
        else:
            e.control.content = "科学計算モード"

        self.update()

    # ボタンを押した時の処理
    def button_clicked(self, e):
        data = e.control.content

        if data == "AC" or self.result.value == "Error":
            self.result.value = "0"
            self.reset()

            if data not in "0123456789.":
                self.update()
                return

        try:
            # 数字と小数点
            if data in "0123456789.":

                if self.new_operand:
                    self.result.value = "0"
                    self.new_operand = False

                if data == ".":
                    if "." not in self.result.value:
                        self.result.value += "."

                elif self.result.value == "0":
                    self.result.value = data

                else:
                    self.result.value += data

                self.waiting = False

            # 四則演算
            elif data in ("+", "-", "*", "/"):

                if self.operator is not None and not self.waiting:
                    value = self.calculate(
                        self.operand1,
                        float(self.result.value),
                        self.operator
                    )
                    self.result.value = self.format_number(value)

                self.operand1 = float(self.result.value)
                self.operator = data
                self.new_operand = True
                self.waiting = True

            # 計算結果
            elif data == "=":

                if self.operator is not None and not self.waiting:
                    value = self.calculate(
                        self.operand1,
                        float(self.result.value),
                        self.operator
                    )
                    self.result.value = self.format_number(value)

                self.reset()

            # パーセント
            elif data == "%":
                value = float(self.result.value) / 100
                self.result.value = self.format_number(value)
                self.new_operand = True
                self.waiting = False

            # 正負の切り替え
            elif data == "+/-":
                if not self.waiting:
                    value = -float(self.result.value)
                    self.result.value = self.format_number(value)

            # 科学計算
            elif data in ("sin", "cos", "tan", "√", "x²", "log"):

                value = float(self.result.value)

                if data == "sin":
                    value = math.sin(math.radians(value % 360))

                elif data == "cos":
                    value = math.cos(math.radians(value % 360))

                elif data == "tan":
                    if value % 180 == 90:
                        raise ValueError
                    value = math.tan(math.radians(value % 180))

                elif data == "√":
                    value = math.sqrt(value)

                elif data == "x²":
                    value = value ** 2

                elif data == "log":
                    value = math.log10(value)

                if data in ("sin", "cos", "tan"):
                    value = round(value, 12)

                self.result.value = self.format_number(value)
                self.new_operand = True
                self.waiting = False

        except (ValueError, ZeroDivisionError, OverflowError):
            self.result.value = "Error"
            self.reset()

        self.update()

    # 数値の表示
    def format_number(self, num):
        if not math.isfinite(num):
            raise ValueError

        if num == 0:
            return "0"

        return format(num, ".12g")

    # 四則演算の処理
    def calculate(self, operand1, operand2, operator):

        if operator == "+":
            return operand1 + operand2

        elif operator == "-":
            return operand1 - operand2

        elif operator == "*":
            return operand1 * operand2

        elif operator == "/":
            return operand1 / operand2

    # リセット
    def reset(self):
        self.operator = None
        self.operand1 = 0
        self.new_operand = True
        self.waiting = False


def main(page: ft.Page):
    page.title = "科学電卓"

    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)