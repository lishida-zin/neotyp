def create_user(name, email):
    if not name or not email:
        raise ValueError("Name and email are required")
    user = {"name": name, "email": email}
    print(f"Created user: {name}")
    return user

class UserService:
    def __init__(self, database):
        self.database = database

    def find_by_id(self, user_id):
        result = self.database.query(user_id)
        if result is None:
            raise NotFoundError(f"User {user_id} not found")
        return result

    def list_all(self):
        return self.database.find_all()

async function fetchData(url) {
    const response = await fetch(url);
    const data = await response.json();
    return data.items.filter(item => item.active);
}

fn process_string(input: &str) -> String {
    let result: Vec<char> = input.chars()
        .filter(|c| c.is_alphabetic())
        .collect();
    result.into_iter().collect()
}
