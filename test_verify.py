from db import verify_staff_credentials

result = verify_staff_credentials('DR-0001', 'sarah.lim@hospital.my')
print("Result:", result)

if result:
    print("Success: Found user")
    print("UserID:", result['userID'])
    print("Role:", result['role'])
else:
    print("Failed: No user found")
