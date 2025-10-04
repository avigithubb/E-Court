import time
from flask import Flask, render_template, request, url_for, redirect
from selenium import webdriver
from selenium.common import ElementNotVisibleException, ElementNotInteractableException, ElementNotSelectableException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import Select
from werkzeug.utils import redirect
from models import Court
from extensions import db
import json

app = Flask(__name__)
edge_webdriver = r"E:\Edge_webdriver\msedgedriver.exe"
edge_options = Options()
service = Service(edge_webdriver)
edge_options.add_experimental_option("detach", True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    body = request.args.get("data")
    case_data = None

    if body:
        try:
            case_data = json.loads(body)  # convert string → dict
            print("Case data:", case_data)
        except json.JSONDecodeError as e:
            case_data = None
            print(e)

    return render_template("index.html", data=case_data)


@app.route('/form-submit', methods=['GET', 'POST'])
def form_submit():
    if request.method == 'POST':
        body = request.form
        form_dict = body.to_dict()
        case_type = form_dict['lst_case']
        case_number = form_dict['txtno']
        case_year = form_dict['txtyear']
        bench_city = form_dict['txtbench']
        state_name = form_dict["state_name"]

        db_query = {
            "state_name": state_name,
            "bench_city": bench_city,
            "case_type": case_type,
            "case_number": case_number,
            "case_year": case_year,
        }



        driver = webdriver.Edge(service=service, options=edge_options)
        driver.get("https://ecourts.gov.in/ecourts_home/static/highcourts.php")

        time.sleep(5)
        state = driver.find_element(By.XPATH, f'//*[@id="main_tab"]/div/div/ul/li/a[normalize-space()="{state_name}"]')
        state.click()

        original_window = driver.current_window_handle
        all_windows = driver.window_handles

        for window in all_windows:
            if window != original_window:
                driver.switch_to.window(window)
                break

        case_status = WebDriverWait(driver, 20).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="main-menu"]/div[1]/ul/li[3]/a')))
        case_status.click()

        time.sleep(5)

        bench = driver.find_element(By.ID, "my_city")

        bench_select = Select(bench)
        bench_select.select_by_value(bench_city)
        time.sleep(10)

        type_dropdown = driver.find_element(By.ID, "lst_caseS")
        case_number_field = driver.find_element(By.ID, "txtnoS")
        year_dropdown = driver.find_element(By.ID, "txtyear")

        time.sleep(5)
        type_select = Select(type_dropdown)
        year_select = Select(year_dropdown)

        time.sleep(5)
        type_select.select_by_value(case_type)
        year_select.select_by_value(case_year)
        case_number_field.send_keys(case_number)

        submit_button = driver.find_element(By.ID, "bt1")
        submit_button.click()

        try:
            case_status = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabViewdhtmlgoodies_tabView1_0"]/table/tbody/tr[7]/td[2]/font')))
            status = case_status.text
            hearing = case_status.text.split("Date: ")[1].split(",")[0]
            case_petitioner = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabViewdhtmlgoodies_tabView1_0"]/table/tbody/tr[16]/td[2]/p')))
            petitioner_name = case_petitioner.text.split("\n")[0].split(" ")[3]
            respondent = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabViewdhtmlgoodies_tabView1_0"]/table/tbody/tr[17]/td[2]/p')))
            respondent_name = respondent.text.split("\n")[0].split("1")[1]
            registered_on = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabViewdhtmlgoodies_tabView1_0"]/table/tbody/tr[2]/td[2]')))
            registration_date = registered_on.text.split("Registered On")[1]
            time.sleep(5)
            judgement = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabTabdhtmlgoodies_tabView1_8"]/span')))
            judgement.click()
            order = WebDriverWait(driver, 10).until(EC.visibility_of_element_located((By.XPATH, '//*[@id="tabViewdhtmlgoodies_tabView1_8"]/table/tbody/tr[3]/td/a')))

            case_data = {
                "parti_name": f"{petitioner_name} vs {respondent_name}",
                "filing_date": registration_date,
                "next_hearing_date": hearing,
                "case_status": status,
                "judgement": order.get_attribute("href")
            }

            log = Court(query=db_query, response=None)
            db.session.add(log)
            db.session.commit()

            log.response = json.dumps(case_data)
            db.session.commit()
        except (ElementNotVisibleException, ElementNotInteractableException, ElementNotSelectableException) as e:
            print("An exception has occurred ", e)
            case_data = None

        return redirect(url_for("index", data=json.dumps(case_data)))
    return None


if __name__ == '__main__':
    app.run(debug=True)