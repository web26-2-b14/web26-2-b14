import json
import math
import re
import requests

from datetime import datetime
from html import unescape
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)


app = Flask(__name__)
app.secret_key = "kbo-project-local-key"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

SEASON_YEAR = 2026
SCHEDULE_FILE = DATA_DIR / f"kbo_{SEASON_YEAR}_schedule.json"


# ==========================================
# KBO 10개 구단 정보
# ==========================================

teams = [
    {
        "name": "LG 트윈스",
        "city": "서울",
        "mark": "LG",
        "logo": "lg.png",
        "stadium": "잠실야구장",
        "color": "#C8102E",
    },
    {
        "name": "KT 위즈",
        "city": "수원",
        "mark": "KT",
        "logo": "kt.png",
        "stadium": "수원 KT 위즈 파크",
        "color": "#E4002B",
    },
    {
        "name": "SSG 랜더스",
        "city": "인천",
        "mark": "SSG",
        "logo": "ssg.png",
        "stadium": "인천 SSG 랜더스필드",
        "color": "#CE0E2D",
    },
    {
        "name": "두산 베어스",
        "city": "서울",
        "mark": "DOOSAN",
        "logo": "doosan.png",
        "stadium": "잠실야구장",
        "color": "#131F3A",
    },
    {
        "name": "KIA 타이거즈",
        "city": "광주",
        "mark": "KIA",
        "logo": "kia.png",
        "stadium": "광주-기아 챔피언스 필드",
        "color": "#EA0029",
    },
    {
        "name": "삼성 라이온즈",
        "city": "대구",
        "mark": "LIONS",
        "logo": "samsung.png",
        "stadium": "대구 삼성 라이온즈 파크",
        "color": "#074CA1",
    },
    {
        "name": "롯데 자이언츠",
        "city": "부산",
        "mark": "GIANTS",
        "logo": "lotte.png",
        "stadium": "사직야구장",
        "color": "#002955",
    },
    {
        "name": "한화 이글스",
        "city": "대전",
        "mark": "EAGLES",
        "logo": "hanwha.png",
        "stadium": "대전 한화생명 볼파크",
        "color": "#F37321",
    },
    {
        "name": "NC 다이노스",
        "city": "창원",
        "mark": "DINOS",
        "logo": "nc.png",
        "stadium": "창원 NC 파크",
        "color": "#3155A4",
    },
    {
        "name": "키움 히어로즈",
        "city": "서울",
        "mark": "HEROES",
        "logo": "kiwoom.png",
        "stadium": "고척스카이돔",
        "color": "#820024",
    },
]


TEAM_NAME_MAP = {
    "LG": "LG 트윈스",
    "KT": "KT 위즈",
    "SSG": "SSG 랜더스",
    "두산": "두산 베어스",
    "KIA": "KIA 타이거즈",
    "삼성": "삼성 라이온즈",
    "롯데": "롯데 자이언츠",
    "한화": "한화 이글스",
    "NC": "NC 다이노스",
    "키움": "키움 히어로즈",
}


# ==========================================
# 구단 소개 정보 (상세 페이지에 표시)
# ==========================================

TEAM_INFO = {
    "LG 트윈스": {
        "founded": "1982",
        "owner": "LG",
        "history": "1982년 MBC 청룡 창단 → 1990년 LG 트윈스",
        "intro": "서울 잠실을 홈으로 하는 구단입니다. 두산 베어스와 잠실야구장을 함께 사용합니다.",
    },
    "KT 위즈": {
        "founded": "2013",
        "owner": "KT",
        "history": "2013년 창단 → 2015년 1군 진입",
        "intro": "수원을 연고로 하는 KBO 10번째 구단입니다. 수원 KT 위즈 파크를 홈으로 사용합니다.",
    },
    "SSG 랜더스": {
        "founded": "2000",
        "owner": "SSG",
        "history": "2000년 SK 와이번스 창단 → 2021년 SSG 랜더스",
        "intro": "인천을 연고로 하는 구단입니다. 인천 SSG 랜더스필드(문학)를 홈으로 사용합니다.",
    },
    "두산 베어스": {
        "founded": "1982",
        "owner": "두산",
        "history": "1982년 OB 베어스 창단 → 1999년 두산 베어스",
        "intro": "서울을 연고로 하는 KBO 원년 구단입니다. LG 트윈스와 잠실야구장을 함께 사용합니다.",
    },
    "KIA 타이거즈": {
        "founded": "1982",
        "owner": "KIA",
        "history": "1982년 해태 타이거즈 창단 → 2001년 KIA 타이거즈",
        "intro": "광주를 연고로 하는 KBO 원년 구단입니다. 광주-기아 챔피언스 필드를 홈으로 사용합니다.",
    },
    "삼성 라이온즈": {
        "founded": "1982",
        "owner": "삼성",
        "history": "1982년 삼성 라이온즈 창단",
        "intro": "대구를 연고로 하는 KBO 원년 구단입니다. 대구 삼성 라이온즈 파크를 홈으로 사용합니다.",
    },
    "롯데 자이언츠": {
        "founded": "1982",
        "owner": "롯데",
        "history": "1982년 롯데 자이언츠 창단",
        "intro": "부산을 연고로 하는 KBO 원년 구단입니다. 사직야구장을 홈으로 사용합니다.",
    },
    "한화 이글스": {
        "founded": "1986",
        "owner": "한화",
        "history": "1986년 빙그레 이글스 창단 → 1994년 한화 이글스",
        "intro": "대전을 연고로 하는 구단입니다. 대전 한화생명 볼파크를 홈으로 사용합니다.",
    },
    "NC 다이노스": {
        "founded": "2011",
        "owner": "NC",
        "history": "2011년 창단 → 2013년 1군 진입",
        "intro": "창원을 연고로 하는 구단입니다. 창원 NC 파크를 홈으로 사용합니다.",
    },
    "키움 히어로즈": {
        "founded": "2008",
        "owner": "키움증권",
        "history": "2008년 우리 히어로즈 창단 → 2010년 넥센 히어로즈 → 2019년 키움 히어로즈",
        "intro": "서울을 연고로 하는 구단입니다. 고척스카이돔을 홈으로 사용합니다.",
    },
}

for _team in teams:
    _team.update(TEAM_INFO.get(_team["name"], {}))


# ==========================================
# 경기장 이름 통일 / 화면 설정
# ==========================================

PER_PAGE = 30

STADIUM_NAMES = {
    "잠실": "잠실야구장",
    "고척": "고척스카이돔",
    "문학": "인천 SSG 랜더스필드",
    "수원": "수원 KT 위즈 파크",
    "대전": "대전 한화생명 볼파크",
    "대구": "대구 삼성 라이온즈 파크",
    "광주": "광주-기아 챔피언스 필드",
    "사직": "사직야구장",
    "창원": "창원 NC 파크",
    "포항": "포항야구장",
    "울산": "울산 문수야구장",
}


def normalize_stadium(name):
    """'대구' 같은 짧은 경기장 이름을 정식 이름으로 바꾼다."""

    name = (name or "").strip()

    return STADIUM_NAMES.get(name, name)


def get_default_month(games):
    """처음 화면에서 보여줄 월을 정한다.

    이번 달에 경기가 있으면 이번 달,
    없으면 오늘 이전에서 경기가 있는 가장 최근 월을 쓴다.
    """

    today_month = datetime.now().month

    months = sorted({
        int(game["date"][5:7])
        for game in games
        if game.get("date")
    })

    if not months:
        return "all"

    if today_month in months:
        return str(today_month)

    past_months = [m for m in months if m <= today_month]

    return str(past_months[-1] if past_months else months[0])


# ==========================================
# 경기 상태 판정
# ==========================================

CANCEL_KEYWORDS = ("취소", "우천", "우설", "연기", "노게임", "서스펜디드")


def get_game_status(game):
    """경기 날짜, 점수, 비고로 경기 상태를 판정한다.

    done    : 점수가 있는 종료 경기
    rainout : 취소/연기 등으로 치러지지 않은 경기
    waiting : 아직 치러지지 않은 예정 경기
    missing : 날짜 형식 오류 등으로 판정 불가
    """

    if (
        game.get("home_score") is not None
        and game.get("away_score") is not None
    ):
        return "done"

    note = game.get("note") or ""

    if any(word in note for word in CANCEL_KEYWORDS):
        return "rainout"

    try:
        game_date = datetime.strptime(
            game.get("date", ""),
            "%Y-%m-%d"
        ).date()

    except (TypeError, ValueError):
        return "missing"

    # 날짜가 지났는데 점수가 없으면 치러지지 않은 경기(취소/연기)
    if game_date < datetime.now().date():
        return "rainout"

    return "waiting"


def get_status_text(game):
    """화면에 표시할 상태 문구를 만든다."""

    status = game.get("status")
    note = (game.get("note") or "").strip()

    if status == "rainout":
        return note or "경기 취소"

    return {
        "done": "경기 종료",
        "waiting": "경기 예정",
    }.get(status, "결과 미수집")


def apply_status(games):
    """모든 경기에 status / status_text를 채운다."""

    for game in games:
        game["status"] = get_game_status(game)
        game["status_text"] = get_status_text(game)
        game["stadium"] = normalize_stadium(game.get("stadium"))


# ==========================================
# KBO 공식 사이트 월별 경기 수집
# ==========================================

def fetch_kbo_games(year, month):
    """KBO 공식 사이트에서 특정 월의 경기 데이터를 가져온다."""

    url = (
        "https://www.koreabaseball.com/"
        "ws/Schedule.asmx/GetScheduleList"
    )

    data = {
        "leId": "1",
        "srIdList": "0,9,6",
        "seasonId": str(year),
        "gameMonth": f"{month:02d}",
        "teamId": "",
    }

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": (
            "https://www.koreabaseball.com/"
            "Schedule/Schedule.aspx"
        ),
        "User-Agent": "Mozilla/5.0",
    }

    response = requests.post(
        url,
        data=data,
        headers=headers,
        timeout=25,
    )

    response.raise_for_status()
    result = response.json()

    games = []
    current_date = None

    for row in result.get("rows", []):

        cells = row.get("row", [])

        if not cells:
            continue

        offset = 0

        # 날짜 정보
        if cells[0].get("Class") == "day":

            date_text = unescape(
                cells[0].get("Text", "")
            )

            match = re.search(
                r"(\d{2})\.(\d{2})",
                date_text
            )

            if match:
                current_date = (
                    f"{year}-"
                    f"{int(match.group(1)):02d}-"
                    f"{int(match.group(2)):02d}"
                )

            offset = 1

        if (
            current_date is None
            or len(cells) <= offset + 1
        ):
            continue

        # 경기 대진 정보
        play_html = cells[offset + 1].get(
            "Text",
            ""
        )

        teams_match = re.search(
            r"<span>([^<]+)</span>"
            r"<em>(.*?)</em>"
            r"<span>([^<]+)</span>",
            play_html,
        )

        if not teams_match:
            continue

        away_raw = unescape(
            teams_match.group(1)
        ).strip()

        score_html = teams_match.group(2)

        home_raw = unescape(
            teams_match.group(3)
        ).strip()

        away_team = TEAM_NAME_MAP.get(
            away_raw,
            away_raw
        )

        home_team = TEAM_NAME_MAP.get(
            home_raw,
            home_raw
        )

        # 점수 정보
        score_match = re.search(
            r"<span[^>]*>(\d+)</span>\s*"
            r"<span>vs</span>\s*"
            r"<span[^>]*>(\d+)</span>",
            score_html,
        )

        away_score = (
            int(score_match.group(1))
            if score_match else None
        )

        home_score = (
            int(score_match.group(2))
            if score_match else None
        )

        # 경기 시간
        time_html = cells[offset].get(
            "Text",
            ""
        )

        time_match = re.search(
            r"(\d{1,2}:\d{2})",
            time_html
        )

        game_time = (
            time_match.group(1)
            if time_match else "-"
        )

        # 경기장
        stadium = ""

        for cell in cells:

            cell_text = unescape(
                re.sub(
                    r"<[^>]+>",
                    " ",
                    cell.get("Text", "")
                )
            ).strip()

            if any(
                place in cell_text
                for place in (
                    "잠실",
                    "고척",
                    "문학",
                    "수원",
                    "대전",
                    "대구",
                    "광주",
                    "사직",
                    "창원",
                    "포항",
                    "울산",
                )
            ):
                stadium = cell_text
                break

        # 비고(우천취소 등): 마지막 칸의 텍스트
        note = ""

        if len(cells) > offset + 2:
            note_text = unescape(
                re.sub(
                    r"<[^>]+>",
                    " ",
                    cells[-1].get("Text", "")
                )
            )
            note = " ".join(note_text.split())

            if note in ("-", "&nbsp;"):
                note = ""

        games.append({
            "date": current_date,
            "time": game_time,
            "away": away_team,
            "home": home_team,
            "away_score": away_score,
            "home_score": home_score,
            "stadium": stadium,
            "note": note,
        })

    return games


# ==========================================
# 시즌 전체 일정 수집
# ==========================================

def fetch_kbo_season_games(year):
    """1월부터 12월까지 전체 경기 데이터를 수집한다."""

    all_games = []
    errors = []

    for month in range(1, 13):

        try:
            month_games = fetch_kbo_games(
                year,
                month
            )

            all_games.extend(month_games)

            print(
                f"{month:02d}월 데이터: "
                f"{len(month_games)}경기"
            )

        except requests.RequestException as error:

            errors.append(
                f"{month}월: {error}"
            )

            print(
                f"{month}월 조회 실패: {error}"
            )

        except (
            ValueError,
            KeyError,
            TypeError
        ) as error:

            errors.append(
                f"{month}월 데이터 형식 오류: {error}"
            )

            print(
                f"{month}월 처리 실패: {error}"
            )

    # 중복 경기 제거
    unique_games = {}

    for game in all_games:

        key = (
            game["date"],
            game["time"],
            game["away"],
            game["home"],
            game["stadium"],
        )

        unique_games[key] = game

    sorted_games = sorted(
        unique_games.values(),
        key=lambda game: (
            game["date"],
            game["time"],
            game["stadium"],
        )
    )

    return sorted_games, errors


# ==========================================
# 경기 데이터 JSON 저장 및 불러오기
# ==========================================

def save_schedule(games):
    """전체 경기 데이터를 JSON 파일로 저장한다."""

    DATA_DIR.mkdir(exist_ok=True)

    with SCHEDULE_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            games,
            file,
            ensure_ascii=False,
            indent=2,
        )


def load_schedule():
    """저장된 경기 데이터를 불러온다."""

    if not SCHEDULE_FILE.exists():
        return None

    try:
        with SCHEDULE_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:

            games = json.load(file)

        return (
            games
            if isinstance(games, list)
            else None
        )

    except (
        OSError,
        json.JSONDecodeError
    ):
        return None


def get_or_download_schedule(force_refresh=False):
    """저장된 데이터가 있으면 사용하고 필요하면 다시 수집한다.

    수집 중 오류가 난 달이 있으면 기존에 저장된 정상 데이터를
    덮어쓰지 않고 그대로 유지한다.
    """

    if not force_refresh:

        saved_games = load_schedule()

        if saved_games is not None:

            return (
                saved_games,
                "저장된 전체 일정 데이터를 불러왔습니다.",
                [],
            )

    games, errors = fetch_kbo_season_games(
        SEASON_YEAR
    )

    saved_games = load_schedule()

    # 모든 달을 정상 수집한 경우: 저장
    if games and not errors:

        save_schedule(games)

        message = (
            f"{SEASON_YEAR}년 전체 일정 "
            f"{len(games)}경기를 수집하고 저장했습니다."
        )

        return games, message, errors

    # 일부 달만 실패한 경우
    if games and errors:

        if saved_games is not None:

            message = (
                f"{len(errors)}개 월 조회에 실패해서 "
                "기존에 저장된 일정을 그대로 유지했습니다. "
                "잠시 후 다시 시도해 주세요."
            )

            return saved_games, message, errors

        save_schedule(games)

        message = (
            f"일부 월({len(errors)}건) 조회에 실패했지만 "
            f"{len(games)}경기를 저장했습니다. "
            "전체 일정 다시 가져오기를 한 번 더 눌러 주세요."
        )

        return games, message, errors

    # 한 경기도 가져오지 못한 경우
    if saved_games is not None:

        message = (
            "새 일정을 가져오지 못해서 "
            "기존에 저장된 일정을 그대로 유지했습니다."
        )

        return saved_games, message, errors

    message = (
        "경기 데이터를 가져오지 못했습니다. "
        "인터넷 연결이나 KBO 서버 상태를 확인해 주세요."
    )

    return games, message, errors


# ==========================================
# 팀별 승률 및 순위 계산
# ==========================================

def make_standings(games):
    """시즌 전체 경기 결과로 팀별 승률, 승차, 최근 10경기, 연속 기록을 계산한다."""

    standings = {
        team["name"]: {
            "name": team["name"],
            "city": team["city"],
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "games": 0,
            "win_rate": 0.0,
            "history": [],
        }
        for team in teams
    }

    ordered_games = sorted(
        games,
        key=lambda game: (
            game.get("date", ""),
            game.get("time", ""),
        ),
    )

    for game in ordered_games:

        home_score = game.get("home_score")
        away_score = game.get("away_score")

        if (
            home_score is None
            or away_score is None
        ):
            continue

        home_team = standings.get(
            game.get("home")
        )

        away_team = standings.get(
            game.get("away")
        )

        if (
            home_team is None
            or away_team is None
        ):
            continue

        home_team["games"] += 1
        away_team["games"] += 1

        if home_score > away_score:

            home_team["wins"] += 1
            away_team["losses"] += 1
            home_team["history"].append("W")
            away_team["history"].append("L")

        elif home_score < away_score:

            away_team["wins"] += 1
            home_team["losses"] += 1
            away_team["history"].append("W")
            home_team["history"].append("L")

        else:

            home_team["draws"] += 1
            away_team["draws"] += 1
            home_team["history"].append("D")
            away_team["history"].append("D")

    for team in standings.values():

        decisions = (
            team["wins"] + team["losses"]
        )

        if decisions:

            team["win_rate"] = (
                team["wins"] / decisions
            )

        # 최근 10경기
        recent = team["history"][-10:]

        recent_text = f'{recent.count("W")}승'

        if recent.count("D"):
            recent_text += f' {recent.count("D")}무'

        recent_text += f' {recent.count("L")}패'

        team["last10"] = (
            recent_text if recent else "-"
        )

        # 연승 / 연패 (무승부는 계산에서 제외)
        decided = [
            result
            for result in team["history"]
            if result != "D"
        ]

        team["streak"] = "-"
        team["streak_type"] = ""

        if decided:

            last_result = decided[-1]
            count = 0

            for result in reversed(decided):

                if result != last_result:
                    break

                count += 1

            word = "승" if last_result == "W" else "패"

            team["streak"] = (
                f"{count}연{word}"
                if count >= 2
                else f"{count}{word}"
            )

            team["streak_type"] = (
                "win" if last_result == "W" else "loss"
            )

    ranked = sorted(
        standings.values(),
        key=lambda team: (
            team["win_rate"],
            team["wins"],
        ),
        reverse=True,
    )

    # 승차: 1위 팀과의 차이
    if ranked:

        leader = ranked[0]

        for team in ranked:

            gap = (
                (leader["wins"] - team["wins"])
                + (team["losses"] - leader["losses"])
            ) / 2

            team["gb"] = gap
            team["gb_text"] = (
                "-" if gap == 0 else f"{gap:.1f}"
            )

    for team in ranked:
        team.pop("history", None)

    return ranked


# ==========================================
# 메인 홈페이지
# ==========================================

@app.route("/", methods=["GET"])
def home():

    selected_date = request.args.get(
        "date",
        ""
    ).strip()

    selected_team = request.args.get(
        "team",
        ""
    ).strip()

    month_arg = request.args.get("month")

    all_games, status_message, errors = (
        get_or_download_schedule()
    )

    # 경기 상태 갱신
    apply_status(all_games)

    # 순위는 필터와 관계없이 시즌 전체 기준
    standings = make_standings(all_games)

    valid_months = {
        "all",
        *(str(month) for month in range(1, 13))
    }

    # 월을 고르지 않았으면 기본 월만 보여준다.
    # (날짜를 직접 골랐다면 전체 월에서 찾는다.)
    if month_arg is None:

        selected_month = (
            "all"
            if selected_date
            else get_default_month(all_games)
        )

    else:

        selected_month = month_arg.strip()

        if selected_month not in valid_months:
            selected_month = "all"

    filtered_games = []

    for game in all_games:

        if (
            selected_date
            and game["date"] != selected_date
        ):
            continue

        if selected_month != "all":

            try:
                game_month = int(
                    game["date"][5:7]
                )

            except (ValueError, IndexError):
                continue

            if game_month != int(selected_month):
                continue

        if selected_team and (
            game["home"] != selected_team
            and game["away"] != selected_team
        ):
            continue

        filtered_games.append(game)

    # 페이지 나누기
    total_filtered = len(filtered_games)

    total_pages = max(
        1,
        math.ceil(total_filtered / PER_PAGE)
    )

    try:
        page = int(request.args.get("page", "1"))

    except ValueError:
        page = 1

    page = min(max(page, 1), total_pages)

    start = (page - 1) * PER_PAGE
    page_games = filtered_games[start:start + PER_PAGE]

    # 페이지 번호 목록 (처음, 끝, 현재 주변만 표시)
    page_numbers = []

    for number in range(1, total_pages + 1):

        if (
            number in (1, total_pages)
            or abs(number - page) <= 2
        ):
            page_numbers.append(number)

        elif page_numbers and page_numbers[-1] is not None:
            page_numbers.append(None)

    return render_template(
        "index.html",
        teams=teams,
        games=page_games,
        standings=standings,
        selected_date=selected_date,
        selected_team=selected_team,
        selected_month=selected_month,
        season_year=SEASON_YEAR,
        total_games=len(all_games),
        total_filtered=total_filtered,
        page=page,
        total_pages=total_pages,
        page_numbers=page_numbers,
        status_message=status_message,
        error_count=len(errors),
    )


# ==========================================
# 구단 상세 페이지
# ==========================================

@app.route("/team/<path:team_name>")
def team_detail(team_name):

    selected_team = next(
        (
            team
            for team in teams
            if team["name"] == team_name
        ),
        None,
    )

    if selected_team is None:
        return "존재하지 않는 구단입니다.", 404

    all_games, status_message, errors = (
        get_or_download_schedule()
    )

    apply_status(all_games)

    standings = make_standings(all_games)

    # 구단 성적과 순위
    record = next(
        (
            item
            for item in standings
            if item["name"] == team_name
        ),
        None,
    )

    rank = next(
        (
            index
            for index, item in enumerate(
                standings,
                start=1
            )
            if item["name"] == team_name
        ),
        "-",
    )

    # 해당 구단의 경기만 추출
    team_games = []

    for original_game in all_games:

        if (
            original_game["home"] != team_name
            and original_game["away"] != team_name
        ):
            continue

        game = original_game.copy()

        if game["home"] == team_name:

            game["opponent"] = game["away"]
            game["location"] = "홈"
            game["team_score"] = game["home_score"]
            game["opponent_score"] = game["away_score"]

        else:

            game["opponent"] = game["home"]
            game["location"] = "원정"
            game["team_score"] = game["away_score"]
            game["opponent_score"] = game["home_score"]

        # 경기 결과
        if game["status"] == "done":

            if game["team_score"] > game["opponent_score"]:

                game["result_text"] = "승리"
                game["result_class"] = "win"

            elif game["team_score"] < game["opponent_score"]:

                game["result_text"] = "패배"
                game["result_class"] = "loss"

            else:

                game["result_text"] = "무승부"
                game["result_class"] = "draw"

            game["score_text"] = (
                f'{game["team_score"]} : '
                f'{game["opponent_score"]}'
            )

        elif game["status"] == "rainout":

            game["result_text"] = game["status_text"]
            game["result_class"] = "cancelled"
            game["score_text"] = game["status_text"]

        elif game["status"] == "waiting":

            game["result_text"] = "경기 예정"
            game["result_class"] = "waiting"
            game["score_text"] = "VS"

        else:

            game["result_text"] = "결과 미수집"
            game["result_class"] = "missing"
            game["score_text"] = "결과 확인 필요"

        team_games.append(game)

    # 날짜와 시간순 정렬
    team_games.sort(
        key=lambda game: (
            game["date"],
            game["time"],
        )
    )

    return render_template(
        "team_detail.html",
        team=selected_team,
        record=record,
        rank=rank,
        games=team_games,
        season_year=SEASON_YEAR,
    )


# ==========================================
# 전체 일정 새로고침
# ==========================================

@app.route("/refresh", methods=["POST"])
def refresh_schedule():

    games, message, errors = (
        get_or_download_schedule(
            force_refresh=True
        )
    )

    flash(
        message,
        "success" if games and not errors else "error",
    )

    return redirect(
        url_for("home")
    )


if __name__ == "__main__":
    app.run(debug=True)