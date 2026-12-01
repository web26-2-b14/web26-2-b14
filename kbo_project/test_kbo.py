from app import (
    fetch_kbo_games,
    fetch_kbo_season_games,
    make_standings,
    SEASON_YEAR,
)


def main():
    print(f"{SEASON_YEAR}년 KBO 전체 일정 테스트를 시작합니다.")

    games, errors = fetch_kbo_season_games(SEASON_YEAR)
    print("수집된 전체 경기 수:", len(games))
    print("월별 오류 수:", len(errors))

    if errors:
        for error in errors:
            print("-", error)

    if games:
        print("\n경기 데이터 예시 5개")
        for game in games[:5]:
            print(game)

        print("\n시즌 누적 경기 결과 기준 승률 계산")
        standings = make_standings(games)
        for rank, team in enumerate(standings, start=1):
            print(
                rank,
                team["name"],
                f'경기 {team["games"]}',
                f'승 {team["wins"]}',
                f'패 {team["losses"]}',
                f'무 {team["draws"]}',
                f'승률 {team["win_rate"]:.3f}',
            )
    else:
        print("경기 데이터가 없습니다. KBO 서버 응답이나 인터넷 연결을 확인하세요.")


if __name__ == "__main__":
    main()
