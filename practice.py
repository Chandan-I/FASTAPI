def sum(num1, num2):
    return num1+num2
def multiply(n,m):
    return n*m
def calculator(operator, num1, num2):
    return operator(num1, num2)
print(calculator(sum, 3, 4))
print(calculator(multiply, 3, 4))