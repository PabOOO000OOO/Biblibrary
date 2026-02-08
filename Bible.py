from abc import ABC, abstractmethod
import os
from typing import List, Optional
import json
from pathlib import Path
class Data(ABC):
    @abstractmethod
    def save(self):
        pass
    @abstractmethod
    def load(self):
        pass
class Chel(ABC):
    def __init__(self, name: str):
        self._name = name  
    @abstractmethod
    def get_menu_options(self):
        pass
    def name(self):
        return self._name
class Kniga():
    def __init__(self, title: str, author: str, is_available: bool = True):
        self.__title = title      
        self.__author = author    
        self.__is_available = is_available
    @property
    def title(self):
        return self.__title
    @property
    def author(self):
        return self.__author
    @property
    def is_available(self):
        return self.__is_available
    @is_available.setter
    def is_available(self, value: bool):
        if isinstance(value, bool):
            self.__is_available = value
        else:
            raise ValueError("Статуc должен быть булевым значением")
    def to_dict(self):
        return {
            'title': self.__title,
            'author': self.__author,
            'is_available': self.__is_available
        }
    @classmethod
    def from_dict(cls, data: dict):
        return cls(data['title'], data['author'], data['is_available'])
    def __str__(self):
        status = "Доступна" if self.__is_available else "Выдана"
        return f"'{self.title}' - {self.author} ({status})"
    
class User(Chel):
    def __init__(self, name: str):
        self._name = name
        self.__vziatie: List[str] = [] 
    def vziat_book(self, book_title: str):
        if book_title not in self.__vziatie:
            self.__vziatie.append(book_title)
    def vernut_book(self, book_title: str):
        if book_title in self.__vziatie:
            self.__vziatie.remove(book_title)
    @property
    def vziatie_books(self):
        return self.__vziatie.copy()
    def get_menu_options(self):
        return [
            "Просмотреть доступные книги",
            "Взять книгу",
            "Вернуть книгу",
            "Просмотреть список взятых книг",
            "Выйти"
        ]
    def to_dict(self):
        return {
            'name': self._name,
            'vziatie_books': self.__vziatie
        }
    @classmethod
    def from_dict(cls, data):
        user = cls(data['name'])
        user.__vziatie = data['vziatie_books']
        return user
    
class Bliotecar(Chel):
    def __init__(self, name: str):
        self._name = name
    def get_menu_options(self):
        return [
            "Добавить новую книгу",
            "Удалить книгу из системы",
            "Зарегистрировать нового пользователя",
            "Просмотреть список всех пользователей",
            "Просмотреть список всех книг",
            "Выйти"
        ]
    def to_dict(self):
        return {'name': self._name}
    @classmethod
    def from_dict(cls, data):
        return cls(data['name'])
    
class LibrarySystem(Data):
    def __init__(self):
        home_dir = Path.home()
        self.__data_dir = home_dir/"library_data_base"
        if not os.path.exists(self.__data_dir):
            os.makedirs(self.__data_dir)
        self.__books: List[Kniga] = [Kniga("Маркхейм","Р. Л. Стивенсон"),
         Kniga("Идиот","Ф. М. Достоевский"),
         Kniga("Униженные и оскорбленные","Ф. М. Достоевский"),
         Kniga("Куст сирени","А. И. Куприн"),
         Kniga("Война и мир","Л. Н. Толстой"),
         Kniga("Гранатовый браслет","А. И. Куприн"),
         Kniga("Двенадцатая ночь","У. Шекспир"),
         Kniga("Гарри Поттер и философский камень","Дж. К. Роулинг"),
         Kniga("Гарри Поттер и Тайная комната","Дж. К. Роулинг"),
         Kniga("Гарри Поттер и узник Азкабана","Дж. К. Роулинг"),
         Kniga("Гарри Поттер и Кубок Огня","Дж. К. Роулинг"),
         Kniga("Гарри Поттер и Орден Феникса","Дж. К. Роулинг"),
         Kniga("Гарри Поттер и Дары Смерти","Дж. К. Роулинг")]           
        self.__users: List[User] = []    
        self.__librarians: List[Bliotecar] = [] 
        self.__now_user: Optional[Chel] = None
        
    
    def show_books_we_have(self):
        """Показать доступные книги"""
        print("Доступные книги")
        books_we_have = [book for book in self.__books if book.is_available]
        if not books_we_have:
            print("Нет доступных книг")
        else:
            for i, book in enumerate(books_we_have, 1):
                print(f"{i}. {book}")

    def vziat_knizhechku_u(self):
        self.show_books_we_have()
        v_nalichii = [book for book in self.__books if book.is_available]
        if not v_nalichii:
            return
        try:
            choice = int(input("Введите номер книги для взятия: ")) -1
            if 0 <= choice < len(v_nalichii):
                book = v_nalichii[choice]
                book.is_available = False
                for user in self.__users:
                    if user.name == self.__now_user.name:
                        user.vziat_book(book.title)
                        break
                print(f"Вы взяли книгу: '{book.title}'")
            else:
                print("Неверный номер книги")
        except ValueError:
            print("Пожалуйста, введите число")

    def vernut_knizhechku_u(self):
        if not isinstance(self.__now_user, User):
            return
        user_books = self.__now_user.vziatie_books
        if not user_books:
            print("У вас нет взятых книг")
            return
        
        print("Ваши книги")
        for i, book_title in enumerate(user_books, 1):
            print(f"{i}. {book_title}")
        
        try:
            choice = int(input("Введите номер книги для возврата: ")) -1
            if 0 <= choice < len(user_books):
                book_title = user_books[choice]
                for book in self.__books:
                    if book.title == book_title:
                        book.is_available = True
                        break
                self.__now_user.vernut_book(book_title)
                print(f"Вы вернули книгу: '{book_title}'")
            else:
                print("Неверный номер книги")
        except ValueError:
            print("Пожалуйста, введите число")

    def show_user_books(self):
        if not isinstance(self.__now_user, User):
            return
        
        books = self.__now_user.vziatie_books
        if not books:
            print("У вас нет взятых книг")
        else:
            print("Ваши книги")
            for i, book_title in enumerate(books, 1):
                print(f"{i}. {book_title}")

    def add_book_bib(self):
        """Добавление новой книги"""
        print("\n=== Добавление новой книги ===")
        title = input("Введите название книги: ").strip()
        author = input("Введите автора книги: ").strip()
        
        if title and author:
            for book in self.__books:
                if book.title.lower() == title.lower() and book.author.lower() == author.lower():
                    print("Такая книга уже есть в системе")
                    return
            
            new_book = Kniga(title, author)
            self.__books.append(new_book)
            print(f"Книга '{title}' добавлена в систему")
        else:
            print("Название и автор не могут быть пустыми")

    def show_all_books(self):
        print("Все книги")
        if not self.__books:
                    print("Нет книг в системе")
        else:
            for i, book in enumerate(self.__books, 1):
                print(f"{i}. {book}")

    def remove_book_bib(self):
        print("Удаление книги")
        self.show_all_books()
        try:
            choice = int(input("Введите номер книги для удаления: ")) - 1
            if 0 <= choice < len(self.__books):
                book = self.__books[choice]
                if not book.is_available:
                    print("Невозможно удалить книгу: она выдана читателю")
                    return
                removed_book = self.__books.pop(choice)
                print(f"Книга '{removed_book.title}' удалена из системы")
            else:
                print("Неверный номер книги")
        except ValueError:
            print("Пожалуйста, введите число")

    def registeration(self):
        print("Регистрация")
        name = input("Введите имя пользователя: ").strip()
        
        if name:
            for user in self.__users:
                if user.name.lower() == name.lower():
                    print("Пользователь с таким именем уже существует")
                    return
            new_user = User(name)
            self.__users.append(new_user)
            print(f"Пользователь '{name}' зарегистрирован")
        else:
            print("Имя не может быть пустым")
    
    def show_all_users(self):
        print("Все пользователи")
        if not self.__users:
            print("Нет зарегистрированных пользователей")
        else:
            for i, user in enumerate(self.__users, 1):
                book_count = len(user.vziatie_books)
                print(f"{i}. {user.name} (книг взято: {book_count})")

    def user_choice(self, choice):
        # Принадлежит ли к классу
        if isinstance(self.__now_user, User):
            self.__user_choice(choice)
        elif isinstance(self.__now_user, Bliotecar):
            self.__bibliotecar_choice(choice)
    
    def __user_choice(self, choice: int):
        """Обработка выбора обычного пользователя"""
        if choice == 1:
            self.show_books_we_have()
        elif choice == 2:
            self.vziat_knizhechku_u()
        elif choice == 3:
            self.vernut_knizhechku_u()
        elif choice == 4:
            self.show_user_books()
    
    def __bibliotecar_choice(self, choice: int):
        """Обработка выбора библиотекаря"""
        if choice == 1:
            self.add_book_bib()
        elif choice == 2:
            self.remove_book_bib()
        elif choice == 3:
            self.registeration()
        elif choice == 4:
            self.show_all_users()
        elif choice == 5:
            self.show_all_books()
    
    def vibor_roli(self):
        print("Добро пожаловать в Библиотеку")
        print("1. Библиотекарь")
        print("2. Пользователь")
        print("3. Выход")
        try:
            vibor = int(input("Выберите роль: "))
            if vibor == 1:
                self.youre_bib()
            elif vibor == 2:
                self.youre_us()
            elif vibor == 3:
                return False
            else:
                print("Неверный выбор")
            return True
        except ValueError:
            print("Пожалуйста, введите число")
            return True
        
    def youre_bib(self):
        print("Вход за библиотекаря")
        name = input("Введите ваше имя: ").strip()
        if not name:
            print("Имя не может быть пустым")
            return
        for librarian in self.__librarians:
            if librarian.name() == name:
                self.__now_user = librarian
                print(f"С возвращением, {name}!")
                return
        new_librarian = Bliotecar(name)
        self.__librarians.append(new_librarian)
        self.__now_user = new_librarian
        print(f"Новый библиотекарь '{name}' создан! Добро пожаловать!")

    def youre_us(self):
        print("Вход за пользователя")
        name = input("Введите ваше имя: ").strip()
        if not name:
            print("Имя не может быть пустым")
            return
        for user in self.__users:
            if user.name.lower() == name.lower():
                self.__now_user = user
                print(f"С возвращением, {name}!")
                return
        new_user = User(name)
        self.__users.append(new_user)
        self.__now_user = new_user
        print(f"Новый пользователь '{name}' создан! Добро пожаловать!")

    def show_menu(self):
        """Показать меню для текущего пользователя"""
        if self.__now_user is None:
            return
        
        print("Меню")
        options = self.__now_user.get_menu_options()
        for i, option in enumerate(options, 1):
            print(f"{i}. {option}")

    def save(self):
        home_dir = Path.home()
        self.__data_dir = home_dir/"library_data_base"
        if not os.path.exists("library_data_base"):
            os.makedirs("library_data_base")
        books_data = [book.to_dict() for book in self.__books]
        with open(f"{self.__data_dir}/books.txt", 'w', encoding='utf-8') as f:
            json.dump(books_data, f, ensure_ascii=False)
        users_data = [user.to_dict() for user in self.__users]
        with open(f"{self.__data_dir}/users.txt", 'w', encoding='utf-8') as f:
            json.dump(users_data, f, ensure_ascii=False)
        librarians_data = [librarian.to_dict() for librarian in self.__librarians]
        with open(f"{self.__data_dir}/librarians.txt", 'w', encoding='utf-8') as f:
            json.dump(librarians_data, f, ensure_ascii=False)
        print("Данные сохранены")

    def load(self):
        home_dir = Path.home()
        self.__data_dir = home_dir/"library_data_base"
        if not os.path.exists(self.__data_dir):
            os.makedirs(self.__data_dir)
        try:
            if os.path.exists(f"{self.__data_dir}/books.txt"):
                with open(f"{self.__data_dir}/books.txt", 'r', encoding='utf-8') as f:
                    books_data = json.load(f)
                self.__books = [Kniga.from_dict(data) for data in books_data]
            if os.path.exists(f"{self.__data_dir}/users.txt"):
                with open(f"{self.__data_dir}/users.txt", 'r', encoding='utf-8') as f:
                    users_data = json.load(f)
                self.__users = [User.from_dict(data) for data in users_data]
            if os.path.exists(f"{self.__data_dir}/librarians.txt"):
                with open(f"{self.__data_dir}/librarians.txt", 'r', encoding='utf-8') as f:
                    librarians_data = json.load(f)
                self.__librarians = [Bliotecar.from_dict(data) for data in librarians_data]
            print("Данные загружены")
        except (FileNotFoundError):
            print("Созданы новые файлы данных")

    def run(self):
        self.load()
        while True:
            if self.__now_user is None:
                if not self.vibor_roli():
                    break
            else:
                self.show_menu()
                try:
                    choice = int(input("Выберите действие: "))
                    options = self.__now_user.get_menu_options()
                    
                    if 1 <= choice <= len(options):
                        if choice == len(options):
                            self.__now_user = None
                            continue
                        self.user_choice(choice)
                    else:
                        print("Неверный выбор")
                except ValueError:
                    print("Пожалуйста, введите число")
        
        self.save() 
        print("Досвидания!")

if __name__ == "__main__":
    system = LibrarySystem()
    system.run()



