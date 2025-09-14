from random import shuffle
from datetime import datetime, timedelta


class Minesweeper:
    def __init__(self, field_sides: tuple, bombs_quantity: int):
        self.field_sides = field_sides
        self.bombs_quantity = bombs_quantity
        self.field_without_bombs = self.setup_field()
        self.field_with_bombs = self.setup_bombs()

    def setup_field(self):
        rows, cols = self.field_sides
        field = [["#" for _ in range(cols)] for _ in range(rows)]
        return field

    def setup_bombs(self):
        rows, cols = self.field_sides
        cells = ["*"] * self.bombs_quantity + ["#"] * (rows * cols - self.bombs_quantity)
        shuffle(cells)
        field = []
        for i in range(rows):
            row = cells[i * cols:(i + 1) * cols]
            field.append(row)
        for i in range(rows):
            for j in range(cols):
                if field[i][j] != "*":
                    count = 0
                    for di in [-1, 0, 1]:
                        for dj in [-1, 0, 1]:
                            if di == 0 and dj == 0:
                                continue
                            ni, nj = i + di, j + dj
                            if 0 <= ni < rows and 0 <= nj < cols and field[ni][nj] == "*":
                                count += 1
                    field[i][j] = str(count)
        return field


class Game(Minesweeper):
    def __init__(self, field_sides: tuple, bombs_quantity: int):
        super().__init__(field_sides, bombs_quantity)
        self.flags_quantity = self.bombs_quantity

    def defusing(self, coordinate: tuple):
        row, col = coordinate
        rows, cols = self.field_sides
        if self.field_with_bombs[row][col] == "*":
            return self.field_with_bombs
        elif self.field_with_bombs[row][col] == "0":
            self.field_without_bombs[row][col] = self.field_with_bombs[row][col]
            for di in [-1, 0, 1]:
                for dj in [-1, 0, 1]:
                    ni, nj = row + di, col + dj
                    if 0 <= ni < rows and 0 <= nj < cols:
                        if self.field_with_bombs[ni][nj] != "*" and self.field_without_bombs[ni][nj] == "#":
                            self.defusing((ni, nj))
            return self.field_without_bombs
        else:
            self.field_without_bombs[row][col] = self.field_with_bombs[row][col]
            return self.field_without_bombs

    def operation_with_flag(self, coordinate: tuple):
        row, col = coordinate
        if self.field_without_bombs[row][col] == "F":
            self.field_without_bombs[row][col] = "#"
            self.flags_quantity += 1
        elif self.field_without_bombs[row][col] == "#" and self.flags_quantity > 0:
            self.field_without_bombs[row][col] = "F"
            self.flags_quantity -= 1
        return self.field_without_bombs

def get_valid_coordinate(prompt, rows, cols):
    while True:
        coord_input = input(prompt)
        try:
            x_str, y_str = coord_input.split(",")
            x, y = int(x_str) - 1, int(y_str) - 1
            if 0 <= y < rows and 0 <= x < cols:
                return y, x
            else:
                print(f"Координати мають бути в межах 1-{cols} по X і 1-{rows} по Y.")
        except ValueError:
            print("Неправильний формат! Введіть у форматі x,y (числа).")

def print_field(field):
    cols = len(field[0])
    print("    " + " ".join(f"{i+1:2}" for i in range(cols)))  # колонки з 1
    for i, row in enumerate(field):
        print(f"{i+1:2}  " + " ".join(f"{cell:2}" for cell in row))  # рядки з 1

def main():
    minesweeper = None
    while True:
        print("\nВас вітає гра сапер!")
        print("1 - Правила гри")
        print("2 - Встановлення рівня складності")
        print("3 - Почати гру")
        print("4 - Вихід")

        choice = input("Ваш вибір: ")
        if choice == "1":
            print("""
Мета гри:
Відкрити всі клітинки без бомб. Якщо відкрити клітинку з бомбою — програш.

Поле:
Поле складається з клітинок у рядках і колонках.
Деякі клітинки містять бомби, інші — порожні.

Правила ходів:
Відкриття клітинки — введіть координати.
Якщо клітинка порожня, відкриваються суміжні порожні клітинки автоматично.
Якщо клітинка з бомбою — гра закінчується.

Позначення бомб:
Функція встановлення прапорця ставить мітку "F" на клітинку з бомбою.
Можна зняти прапорець повторним введенням координат.

Як виграти:
Відкрити всі клітинки без бомб. Прапорці допомагають не наступити на бомбу.""")
        elif choice == "2":
            while True:
                print("""
Рівні складності:
1) Початковий (10x10, 10 мін);
2) Середній (18x14, 40 мін);
3) Експертний (24x20, 99 мін).
""")
                level_choice = input("Виберіть рівень (1-3): ")
                if level_choice == "1":
                    minesweeper = Minesweeper((10, 10), 10)
                    break
                elif level_choice == "2":
                    minesweeper = Minesweeper((18, 14), 40)
                    break
                elif level_choice == "3":
                    minesweeper = Minesweeper((24, 20), 99)
                    break
                else:
                    print("\nНеправильний вибір!")
        elif choice == "3":
            if not minesweeper:
                print("\nСпочатку встановіть складність!")
                continue

            while True:
                game = Game(minesweeper.field_sides, minesweeper.bombs_quantity)
                print("\nГра почалась!")
                start_time = datetime.now()

                while True:
                    print_field(game.field_without_bombs)
                    print(f"Залишилось прапорців: {game.flags_quantity}")

                    while True:
                        action = input("1 - відкрити клітинку, 2 - поставити/прибрати прапорець: ")
                        if action in ["1", "2"]:
                            break
                        print("\nВведіть 1 або 2")

                    rows, cols = game.field_sides
                    coordinate = get_valid_coordinate("Введіть координати у форматі x,y: ", rows, cols)

                    if action == "1":
                        result = game.defusing(coordinate)
                        if result == game.field_with_bombs:
                            end_time = datetime.now()
                            duration = end_time - start_time
                            duration = duration - timedelta(microseconds=duration.microseconds)
                            print("\nВи наступили на міну! Гру закінчено!")
                            print(f"Гра тривала {duration}")
                            print_field(game.field_with_bombs)
                            break
                        all_clear = not any(
                            game.field_without_bombs[i][j] == "#" and game.field_with_bombs[i][j] != "*"
                            for i in range(rows) for j in range(cols)
                        )
                        if all_clear:
                            end_time = datetime.now()
                            duration = end_time - start_time
                            duration = duration - timedelta(microseconds=duration.microseconds)
                            print("\nВітаємо! Ви відкрили всі клітинки без мін! 🎉")
                            print(f"Гра тривала {duration}")
                            break
                    elif action == "2":
                        game.operation_with_flag(coordinate)

                while True:
                    post_game = input("1 - Зіграти заново, 2 - Повернутися в меню: ")
                    if post_game in ["1", "2"]:
                        break
                    print("\nВведіть 1 або 2")
                if post_game == "2":
                    break

        elif choice == "4":
            print("\nДо побачення!")
            break
        else:
            print("\nВведіть 1-4")

if __name__ == "__main__":
    main()
