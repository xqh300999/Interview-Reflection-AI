from deck_content import SLIDES


for slide in SLIDES:
    print(
        f"{slide['n']:>2} | {slide['time']:>11} | {slide['minutes']:>4} | "
        f"{slide['title']} | {slide['key']}"
    )
print("TOTAL", sum(slide["minutes"] for slide in SLIDES))
