import asyncio
import json
from datetime import datetime
from pathlib import Path

import flet as ft
import requests


JMA_URL = "https://www.jma.go.jp/bosai"
ASSETS = Path(__file__).resolve().parent / "assets"
TOKYO = "130000"
WEEKDAYS = "月火水木金土日"


def get_json(path):
    response = requests.get(f"{JMA_URL}/{path}", timeout=10)
    response.raise_for_status()
    return response.json()


def load_weather_codes():
    path = ASSETS / "weather_codes.json"
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)


def make_weather_card(date_text, code, description, weather_codes):
    day = datetime.fromisoformat(date_text)
    weekday = WEEKDAYS[day.weekday()]
    mapping = weather_codes.get(code)
    filename = mapping[0] if mapping else f"{code}.svg"
    label = description.replace("　", " ").strip()
    if not label:
        label = mapping[3] if mapping else f"天気コード {code}"

    icon = f"weather/{filename}"
    if not (ASSETS / icon).is_file():
        icon = f"{JMA_URL}/forecast/img/{filename}"

    return ft.Container(
        width=160,
        padding=12,
        border_radius=12,
        bgcolor=ft.Colors.WHITE,
        content=ft.Column(
            [
                ft.Text(
                    f"{day:%m/%d}（{weekday}）",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Image(src=icon, width=80, height=48, semantics_label=label),
                ft.Text(label, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def make_forecast_controls(reports, weather_codes):
    controls = []

    for index, report in enumerate(reports):
        period = "短期予報" if index == 0 else "週間予報"
        published = datetime.fromisoformat(report["reportDatetime"])
        section = []

        for series in report["timeSeries"]:
            for area in series["areas"]:
                codes = area.get("weatherCodes")
                if not codes:
                    continue

                descriptions = area.get("weathers", [""] * len(codes))
                cards = [
                    make_weather_card(date, code, description, weather_codes)
                    for date, code, description in zip(
                        series["timeDefines"], codes, descriptions
                    )
                ]

                section.extend(
                    [
                        ft.Text(
                            area["area"]["name"],
                            size=17,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Row(cards, wrap=True, spacing=8, run_spacing=8),
                    ]
                )

        if section:
            controls.extend(
                [
                    ft.Text(period, size=22, weight=ft.FontWeight.BOLD),
                    ft.Text(f"{report['publishingOffice']} · {published:%m/%d %H:%M} 発表"),
                    *section,
                ]
            )

    return controls


async def main(page: ft.Page):
    page.title = "週間天気予報"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.BLUE_GREY_50
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    weather_codes = load_weather_codes()
    offices = {}
    request_number = 0

    forecast = ft.Column(
        [ft.Text("地域を選ぶと天気予報が表示されます。")],
        spacing=12,
    )
    region_status = ft.Text("地域一覧を取得中…")

    async def show_forecast(code):
        nonlocal request_number
        request_number += 1
        current_request = request_number
        name = offices[code]["name"]
        title = ft.Text(name, size=26, weight=ft.FontWeight.BOLD)
        forecast.controls = [title, ft.ProgressBar(), ft.Text("予報を取得中…")]
        page.update()

        async def retry(event):
            await show_forecast(code)

        try:
            reports = await asyncio.to_thread(
                get_json, f"forecast/data/forecast/{code}.json"
            )
            controls = make_forecast_controls(reports, weather_codes)
        except (requests.RequestException, KeyError, TypeError, ValueError):
            controls = []

        # 別の地域に切り替えた後は、古い応答で画面を上書きしない。
        if current_request != request_number:
            return

        if controls:
            forecast.controls = [title, *controls, ft.Text("出典  気象庁", size=12)]
        else:
            forecast.controls = [
                title,
                ft.Text("天気予報を取得できませんでした。"),
                ft.TextButton("再試行", on_click=retry),
            ]
        page.update()

    async def select_region(event):
        code = event.control.value
        if code in offices:
            await show_forecast(code)

    dropdown = ft.Dropdown(
        label="地域",
        options=[],
        disabled=True,
        on_select=select_region,
    )

    async def load_regions(event=None):
        nonlocal offices
        retry_regions.visible = False
        region_status.visible = True
        region_status.value = "地域一覧を取得中…"
        page.update()

        try:
            data = await asyncio.to_thread(get_json, "common/const/area.json")
            offices = data["offices"]
        except (requests.RequestException, KeyError, TypeError, ValueError):
            region_status.value = "地域一覧を取得できませんでした。"
            retry_regions.visible = True
            page.update()
            return

        dropdown.options = [
            ft.DropdownOption(key=code, text=office["name"])
            for code, office in offices.items()
        ]
        dropdown.disabled = False
        region_status.visible = False
        if TOKYO in offices:
            dropdown.value = TOKYO
            await show_forecast(TOKYO)
        else:
            page.update()

    retry_regions = ft.TextButton("再試行", on_click=load_regions, visible=False)

    header = ft.Container(
        content=ft.Text(
            "週間天気予報",
            size=24,
            color=ft.Colors.WHITE,
            weight=ft.FontWeight.BOLD,
        ),
        padding=16,
        bgcolor=ft.Colors.BLUE_GREY_900,
        border_radius=12,
    )

    sidebar = ft.Container(
        content=ft.Column(
            [
                ft.Text("地域を選択", size=18, weight=ft.FontWeight.BOLD),
                dropdown,
                region_status,
                retry_regions,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=16,
        bgcolor=ft.Colors.WHITE,
        border_radius=12,
        col={"xs": 12, "md": 4, "lg": 3},
    )

    forecast_section = ft.Container(
        content=forecast,
        padding=16,
        col={"xs": 12, "md": 8, "lg": 9},
    )

    page.add(
        ft.Column(
            [
                header,
                ft.ResponsiveRow(
                    [sidebar, forecast_section],
                    spacing=16,
                    run_spacing=16,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )
    await load_regions()


if __name__ == "__main__":
    ft.run(main, assets_dir=str(ASSETS))