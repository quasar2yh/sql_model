from sqlmodel import Field, Session, SQLModel, create_engine, select, or_, col, text
from dotenv import load_dotenv
import os 

load_dotenv()
USER_NAME = os.getenv("DB_USERNAME")
PASSWORD = os.getenv("DB_PASSWORD")
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_URI = f"postgresql://{USER_NAME}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}"

class Hero(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    # name: str = Field(index=True)  # 인덱스 설정법
    secret_name: str
    age: int | None = None


engine = create_engine(DB_URI, echo=True)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def create_heroes():
    hero_1 = Hero(name="Deadpond", secret_name="Dive Wilson")
    hero_2 = Hero(name="Spider-Boy", secret_name="Pedro Parqueador")
    hero_3 = Hero(name="Rusty-Man", secret_name="Tommy Sharp", age=48)

    with Session(engine) as session:
        session.add(hero_1)
        session.add(hero_2)
        session.add(hero_3)
        session.commit()


def create_bulk_heroes():
    """
    대량 INSERT
    """
    bulk_heros = []
    for i in range(1, 101):
        hero = Hero(
            name=f"Hero-name{i}",
            secret_name=f"Secret-name{i}",
            age=i if i % 10 == 0 else i 
        )
        bulk_heros.append(hero)
    
    # 모든 영웅을 한 번에 추가
    with Session(engine) as session:
        session.add_all(bulk_heros)
        session.commit()
        print(f"총 {len(bulk_heros)}명의 영웅이 성공적으로 추가되었습니다.")


def select_heroes():
    """
    Select와 함게 where 절
    """
    with Session(engine) as session:
        # statement = select(Hero).where(Hero.age > 35)
        # statement = select(Hero).where(Hero.name == "Deadpond")
        # statement = select(Hero).where(Hero.age >= 35, Hero.age < 40)  # and
        statement = select(Hero).where(or_(Hero.age <= 35, Hero.age > 90))  # or
        # statement = select(Hero).where(col(Hero.age) >= 35)  # 모델 선언에 None이 있는데 쿼리에 비교연산자를 사용하면 IDE에서 에러 표기 가능성 있음 -> col 사용시 없어짐
        results = session.exec(statement)
        for hero in results:
            print(hero)


def select_one_heros():
    """
    하나의 레코드만 조회
    """
    with Session(engine) as session:
        # hero = session.exec(select(Hero).where(Hero.name == "Deadpond")).one()  # 한문장으로 표현
        # hero = session.get(Hero, 50)
        # print("Hero:", hero)
        statement = select(Hero).where(or_(Hero.age <= 35, Hero.age > 90))
        result = session.exec(statement).first()
        print(result)

def select_limit_offset_heros():
    """
    select_limit_offset_heros
    """
    with Session(engine) as session:
        statement = select(Hero).offset(6).limit(3)
        results = session.exec(statement).all()
        for result in results:
            print(result)

def raw_sql_with_fstring(name: str):
    # 문자열 결합으로 동적 쿼리 생성 (취약: SQL Injection 위험)
    query = text(f"SELECT * FROM hero WHERE name = '{name}'")
    with Session(engine) as session:
        results = session.exec(query).all()  # SQLModel의 exec()로 raw SQL 실행, 하지만 unsafe
        for result in results:
            print(result)

def raw_sql_with_binding(name: str):
    # parameterized 
    query = text(f"SELECT * FROM hero WHERE name = :name")
    with Session(engine) as session:
        results = session.execute(query, {"name":name}).all()  # exec 대신에 execute를 사용해야 함
        for result in results:
            print(result)

def main():
    # create_db_and_tables()
    # create_heroes()
    # create_bulk_heroes()
    # select_one_heros()
    # select_heroes()
    # select_limit_offset_heros()
    # raw_sql_with_fstring("Deadpond")
    raw_sql_with_binding("Deadpond")

if __name__ == "__main__":
    main()

