# LORDNINE 신규 서버 연결

각 PC의 기존 `config_json/client_config.json`에서 `server_url`만 신규 서버 주소로 변경한다. 이 파일은 Git에서 제외되어 있으므로 각 PC에서 직접 수정해야 한다.

```json
{
  "server_url": "http://192.168.50.29:5010",
  "computer_id": "PC01"
}
```

서버가 다른 IP에서 실행되면 실제 주소를 사용한다. 기존 PC별 ID와 나머지 설정은 유지한다. LORDNINE 서버에서 `python server.py`를 실행한 다음 클라이언트에서 `python client.py`를 실행한다.

캐릭터 등록, 명령, 상태 확인, 다이아 및 실행 이력은 기존 Socket.IO 이벤트를 사용한다. 서버는 실행 결과와 오류를 캐릭터별로 표시한다.

현재 미구현 버튼: 우편, 창정렬, 불, 물, 파티해제, 귀환, 파던입장. 기존 JSON은 유지하며 실행 요청 시 미지원 오류와 작업 종료를 서버에 전달한다. 기존 게임 루틴은 수정하지 않는다.
