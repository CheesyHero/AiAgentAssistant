import sys

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: calculator.py num1 num2")
    else:
        try:
            num1 = float(sys.argv[1])
            num2 = float(sys.argv[2])
            sum_result = num1 + num2
            print(f"{num1} + {num2} = {sum_result}")
        except ValueError:
            print("Invalid input. Please provide numbers.")