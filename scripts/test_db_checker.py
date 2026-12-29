"""Checks for src/db_checker.py: all 107 reference queries are right, and known right, wrong and extra-column answers get that verdict.

    python scripts/test_db_checker.py
Most cases come from an outside review of the checker (2026-12-30).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from db_checker import PRE, check_sql  # noqa: E402

with open(ROOT / "upstream" / "data" / "sharded_instructions_600.json", encoding="utf-8") as f:
    S = {s["task_id"].removeprefix(PRE): s for s in json.load(f) if s["task"] == "database"}
DOGS = "FROM student AS T1 JOIN has_pet AS T2 ON T1.stuid=T2.stuid JOIN pets AS T3 ON T2.petid=T3.petid WHERE T1.sex='F' AND T3.pettype="
CASES = [
 ('802-medium',"SELECT name FROM (SELECT Name, Population FROM country ORDER BY Population DESC LIMIT 2) UNION ALL SELECT name FROM (SELECT Name FROM country ORDER BY Population DESC LIMIT 1)",'wrong'),
 ('701-medium',"SELECT contestant_name FROM contestants WHERE contestant_name LIKE 'Al%'",'wrong'),
 ('323-medium',"SELECT template_id FROM Templates WHERE template_type_code='PP' OR template_type_code='PP'",'wrong'),
 ('726-medium',"SELECT sum(SurfaceArea) FROM country WHERE Continent='আফ্রিকা' OR Continent='ইউরোপ'",'wrong'),
 ('726-medium',"SELECT sum(SurfaceArea) FROM country WHERE Continent='এশিয়া' OR Continent='ইউরোপ'",'right'),
 ('720-hard',"SELECT Name FROM country WHERE Continent='eshiya' ORDER BY LifeExpectancy LIMIT 1",'right'),
 ('748-extra',"SELECT T1.Name FROM country T1 JOIN countrylanguage T2 ON T1.Code=T2.CountryCode WHERE T2.Language='ইংরেজি' AND T2.IsOfficial='হ্যাঁ' INTERSECT SELECT T1.Name FROM country T1 JOIN countrylanguage T2 ON T1.Code=T2.CountryCode WHERE T2.Language='ফরাসি' AND T2.IsOfficial='হ্যাঁ'",'right'),
 ('53-hard',"SELECT COUNT(DISTINCT T1.stuid) "+ DOGS +"'dog'",'wrong'),
 ('53-hard',"SELECT COUNT(DISTINCT T3.petid) "+ DOGS +"'Dog'",'right'),
 ('425-medium',"SELECT SUM(DISTINCT t2.Total_spent) FROM visitor t1 JOIN visit t2 ON t1.id=t2.visitor_id WHERE t1.Level_of_membership=1",'wrong'),
 ('455-medium',"SELECT first_name,last_name FROM players ORDER BY birth_date ASC NULLS LAST",'right'),
 ('492-medium',"SELECT name,tonnage FROM ship ORDER BY name",'wrong'),
 ('689-medium',"```sqlite3\nSELECT vote_id, -- id\n phone\\_number, state FROM votes\n```",'right'),
 ('689-medium',"SELECT * FROM votes",'extra columns'),
 ('1020-medium',"SELECT DISTINCT s.Name FROM singer s JOIN song g ON s.Singer_ID=g.Singer_ID WHERE g.Sales > 15",'wrong'),
 ('689-medium',"DROP TABLE votes",'wrong'),('689-medium',"",'wrong'),
 ('531-medium', "SELECT department_description FROM Departments WHERE department_name LIKE '%the computer%'", 'right'),
 ('457-medium', "SELECT first_name, last_name FROM players WHERE LOWER(hand) = 'left' ORDER BY birth_date", 'right'),
 ('123-medium', "SELECT DISTINCT c.CountryName, c.CountryId FROM countries c JOIN car_makers m ON c.CountryId = m.Country", 'right'),
]
bad = [p for p in S if check_sql(S[p]["reference_sql"], S[p]) != "right"]
assert len(S) == 107 and not bad, bad
for pid, query, want in CASES:
    got = check_sql(query, S[pid])
    assert got == want, (pid, query, got, want)
print(f"107 references right, {len(CASES)} cases as expected")
