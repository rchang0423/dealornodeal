import flet as ft
import random

def main(page: ft.Page):
    page.title = "Deal or No Deal"
    page.bgcolor = ft.Colors.BLUE_GREY_900
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.window_width = 1000
    page.window_height = 800
    page.scroll = ft.ScrollMode.ADAPTIVE

    amounts = [1, 5, 10, 25, 50, 100, 250, 500, 1000, 2500,
               5000, 7500, 10000, 15000, 20000, 30000,
               40000, 50000, 75000, 100000]

    #elements
    cases = {}
    case_buttons = []
    player_case = None
    opened_cases = []
    game_over = False
    banker_offer = 0

    cases_to_open = [6, 5, 4, 3, 2, 1, 1, 1, 1]
    round_index = 0
    opened_this_round = 0
    waiting_for_decision = False

    #page layout
    title = ft.Text("Deal or No Deal", size=35, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE)
    instructions = ft.Text("Pick one case to keep. Then open other cases.", size=14, color=ft.Colors.WHITE, text_align=ft.TextAlign.CENTER)
    info_text = ft.Text("Choose your personal case.", size=18, color=ft.Colors.YELLOW_200, weight=ft.FontWeight.BOLD)
    player_case_text = ft.Text("Your case: None", size=16, color=ft.Colors.WHITE)
    offer_text = ft.Text("Banker offer: $0", size=20, color=ft.Colors.GREEN_200, weight=ft.FontWeight.BOLD)
    result_text = ft.Text("", size=18, color=ft.Colors.ORANGE_200, weight=ft.FontWeight.BOLD)

    deal_button = ft.ElevatedButton("Deal", bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, disabled=True)
    no_deal_button = ft.ElevatedButton("No Deal", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, disabled=True)
    restart_button = ft.ElevatedButton("Restart", bgcolor=ft.Colors.BLUE_400, color=ft.Colors.WHITE)

    cases_grid = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    #game setup
    def start_game():
        nonlocal cases, player_case, opened_cases, game_over, banker_offer
        nonlocal round_index, opened_this_round, waiting_for_decision

        random.shuffle(amounts)

        cases = {}
        opened_cases = []
        player_case = None
        game_over = False
        banker_offer = 0
        round_index = 0
        opened_this_round = 0
        waiting_for_decision = False

        case_buttons.clear()
        cases_grid.controls.clear()

        case_num = 1
        for row in range(4):
            row_controls = ft.Row(spacing=10, alignment=ft.MainAxisAlignment.CENTER)
            for col in range(5):
                button = ft.ElevatedButton(
                    content=ft.Text(f"💼 {case_num}"),
                    width=120, height=60,
                    bgcolor=ft.Colors.AMBER_400,
                    data=case_num,
                    on_click=case_click
                )
                cases[case_num] = amounts[case_num - 1]
                case_buttons.append(button)
                row_controls.controls.append(button)
                case_num += 1
            cases_grid.controls.append(row_controls)

        info_text.value = "Pick your personal case!"
        player_case_text.value = "Your case: None"
        offer_text.value = "Banker offer: $0"
        result_text.value = ""
        deal_button.disabled = True
        no_deal_button.disabled = True
        page.update()

    #cases
    def case_click(e):
        nonlocal player_case, game_over, waiting_for_decision

        if game_over or waiting_for_decision:
            if waiting_for_decision:
                info_text.value = "Please choose DEAL or NO DEAL first!"
                page.update()
            return

        selected = e.control.data
        button = e.control

        if player_case is None:
            player_case = selected
            button.content.value = f"⭐ {selected} ⭐"
            button.bgcolor = ft.Colors.BLUE_400
            button.disabled = True
            player_case_text.value = f"Your case: #{selected}"
            info_text.value = f"Open {cases_to_open[0]} cases"
            page.update()
        elif selected != player_case:
            open_case(selected, button)
        else:
            info_text.value = "You can't open your own case!"
            page.update()

    def open_case(case_num, button):
        nonlocal round_index, opened_this_round, banker_offer, waiting_for_decision

        amount = cases[case_num]
        opened_cases.append(amount)

        button.content.value = f"${amount}"
        button.bgcolor = ft.Colors.GREY_600
        button.disabled = True

        opened_this_round += 1
        need_to_open = cases_to_open[round_index]

        if opened_this_round >= need_to_open:
            banker_offer = calculate_offer()
            offer_text.value = f"Banker offers: ${banker_offer}"
            info_text.value = "DEAL or NO DEAL?"

            deal_button.disabled = False
            no_deal_button.disabled = False
            waiting_for_decision = True

            for btn in case_buttons:
                if btn.data != player_case and not btn.disabled:
                    btn.disabled = True
        else:
            remaining = need_to_open - opened_this_round
            info_text.value = f"Open {remaining} more case(s)"

        page.update()
        check_final()

    #dealer calculations
    def calculate_offer():
        total = 0
        count = 0

        for case_num in cases:
            if case_num == player_case:
                pass
            else:
                amount = cases[case_num]

                if amount in opened_cases:
                    pass
                else:
                    total = total + amount
                    count = count + 1

        if count == 0:
            offer = cases[player_case] / 2
        else:
            offer = total / count

        offer = int(offer)

        if offer >= 10000:
            offer = offer - 1000
        else:
            if offer >= 1000:
                offer = offer - 200
            else:
                if offer >= 100:
                    offer = offer - 50

        if offer < 1:
            offer = 1

        return offer

    #dealer buttons
    def deal_click(e):
        nonlocal game_over
        game_over = True
        player_amount = cases[player_case]

        result_text.value = f"You won ${banker_offer}!\nYour case had ${player_amount}"
        info_text.value = "Good deal! You beat the case!" if banker_offer > player_amount else "Bad deal! Your case had more!"

        deal_button.disabled = True
        no_deal_button.disabled = True
        for btn in case_buttons:
            btn.disabled = True
        page.update()

    def no_deal_click(e):
        nonlocal round_index, opened_this_round, waiting_for_decision

        round_index += 1
        opened_this_round = 0
        waiting_for_decision = False

        deal_button.disabled = True
        no_deal_button.disabled = True

        if round_index < len(cases_to_open):
            need_to_open = cases_to_open[round_index]
            info_text.value = f"Open {need_to_open} cases"

            for btn in case_buttons:
                if btn.data != player_case and btn.content.value.startswith("💼"):
                    btn.disabled = False
                    btn.bgcolor = ft.Colors.AMBER_400
        else:
            reveal_final_case()

        page.update()

    def reveal_final_case():
        nonlocal game_over
        game_over = True
        player_amount = cases[player_case]

        for btn in case_buttons:
            if btn.data == player_case:
                btn.content.value = f"${player_amount}"
                btn.bgcolor = ft.Colors.GREEN_600
                btn.disabled = True

        result_text.value = f"Game Over! Your case had ${player_amount}"
        info_text.value = "Thanks for playing!"
        deal_button.disabled = True
        no_deal_button.disabled = True
        page.update()

    def check_final():
        remaining = sum(1 for btn in case_buttons if btn.data != player_case and btn.content.value.startswith("💼"))
        if remaining == 0 and player_case is not None and not game_over and not waiting_for_decision:
            reveal_final_case()

    def restart_click(e):
        start_game()

    deal_button.on_click = deal_click
    no_deal_button.on_click = no_deal_click
    restart_button.on_click = restart_click

    page.add(
        title, instructions, ft.Divider(),
        info_text, player_case_text, offer_text,
        cases_grid,
        ft.Row([deal_button, no_deal_button, restart_button], alignment=ft.MainAxisAlignment.CENTER),
        result_text
    )
    start_game()

ft.run(main)