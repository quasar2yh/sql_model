from sqlmodel import Field, SQLModel, create_engine, Session, select
from dotenv import load_dotenv
import os 

load_dotenv()
USER_NAME = os.getenv("DB_USERNAME")
PASSWORD = os.getenv("DB_PASSWORD")
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_URI = f"postgresql://{USER_NAME}:{PASSWORD}@{HOST}:{PORT}/{DB_NAME}"


class Team(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    headquarters: str


class Hero(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    secret_name: str
    age: int | None = Field(default=None, index=True)
    team_id: int | None = Field(default=None, foreign_key="team.id")


engine = create_engine(DB_URI, echo=True)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def create_heroes():
    with Session(engine) as session:
        team_preventers = Team(name="Preventers", headquarters="Sharp Tower")
        team_z_force = Team(name="Z-Force", headquarters="Sister Margaret's Bar")
        session.add(team_preventers)
        session.add(team_z_force)
        session.commit()

        hero_deadpond = Hero(name="Deadpond", secret_name="Dive Wilson", team_id=team_z_force.id)
        hero_rusty_man = Hero(name="Rusty-Man", secret_name="Tommy Sharp", age=48, team_id=team_preventers.id)
        hero_spider_boy = Hero(name="Spider-Boy", secret_name="Pedro Parqueador")  # team_id=None

        session.add(hero_deadpond)
        session.add(hero_rusty_man)
        session.add(hero_spider_boy)
        session.commit()
        session.refresh(hero_deadpond)
        session.refresh(hero_rusty_man)
        session.refresh(hero_spider_boy)

        print("Created hero:", hero_deadpond)  # team_id 표시
        print("Created hero:", hero_rusty_man)  # team_id 표시
        print("Created hero:", hero_spider_boy)  # team_id 표시

def select_heroes():
    with Session(engine) as session:
        # INNER JOIN (팀 있는 Hero만)
        statement = select(Hero, Team).join(Team)
        results = session.exec(statement)
        for hero, team in results:
            print("Hero:", hero.name, "Team:", team.name if team else None)

        # LEFT OUTER JOIN (모든 Hero 포함, 팀 없으면 None)
        statement = select(Hero, Team).join(Team, isouter=True)
        results = session.exec(statement)
        for hero, team in results:
            print("Hero:", hero.name, "Team:", team.name if team else "No team")
        

def update_connection():
    with Session(engine) as session:
        # Spider-Boy를 Preventers 팀으로 이동
        hero_spider_boy = session.exec(select(Hero).where(Hero.name=="Spider-Boy")).one()
        team_preventers = session.exec(select(Team).where(Team.name == "Preventers")).one()

        hero_spider_boy.team_id = team_preventers.id
        session.add(hero_spider_boy)
        session.commit()
        session.refresh(hero_spider_boy)
        print("Updated hero:", hero_spider_boy)  # team_id 변경 확인



def main():
    # create_db_and_tables()
    # create_heroes()
    select_heroes()
    # update_connection()



if __name__ == "__main__":
    main()