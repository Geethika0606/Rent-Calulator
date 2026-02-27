#rent calculator in python - @codingwithsagar

## Inputs we need from the user
# Total rent
# Total food ordered for snacking
# Electricity units spend
# Charge per unit 
# Persons living in room/flat

## Output
# Total amount you've to pay is
rent = int(input("Enter your hostel/flat rent = "))
food = int(input("Enter the amount of food ordered = "))
electricity_spend = float(input("Enter the total of electricity spend = "))
charge_per_unit = float(input("Enter the charge per unit = "))
persons = int(input("Enter the number of persons living in room/flat = "))
names = []
for i in range(persons):
    name = input(f"Enter name of person {i+1} = ")
    names.append(name)
total_bill = electricity_spend * charge_per_unit

output = (food + rent + total_bill) // persons
for name in names:
    print(f"\nHello {name},")
    print("Each person will pay =", round(output, 2))
