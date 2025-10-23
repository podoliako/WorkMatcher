import requests
import pandas as pd
from time import sleep


def get_vacancies(text, area=1, pages=1):
    """
    Fetch vacancies from hh.ru API and return as pandas DataFrame
    """
    base_url = "https://api.hh.ru/vacancies"
    headers = {"User-Agent": "Mozilla/5.0"}
    vacancies = []

    for page in range(pages):
        params = {
            "text": text,
            "area": area,
            "page": page,
            "per_page": 20
        }
        r = requests.get(base_url, headers=headers, params=params)
        r.raise_for_status()
        data = r.json()

        for item in data["items"]:
            vacancy_id = item["id"]

            # --- extra request to get description ---
            vacancy_url = f"{base_url}/{vacancy_id}"
            r_vac = requests.get(vacancy_url, headers=headers)
            r_vac.raise_for_status()
            vacancy_data = r_vac.json()

            vacancies.append({
                "id": vacancy_id,
                "name": item["name"],
                "company": item["employer"]["name"] if item.get("employer") else None,
                "salary_from": item["salary"]["from"] if item.get("salary") else None,
                "salary_to": item["salary"]["to"] if item.get("salary") else None,
                "currency": item["salary"]["currency"] if item.get("salary") else None,
                "city": item["area"]["name"],
                "published": item["published_at"],
                "url": item["alternate_url"],
                "description": vacancy_data.get("description")
            })

            # small delay to avoid rate limiting
            sleep(0.2)

    return pd.DataFrame(vacancies)


# Example usage
if __name__ == "__main__":
    df = get_vacancies("Python разработчик", area=1, pages=3)
    print(df)
    df.to_csv('vacs.csv')
