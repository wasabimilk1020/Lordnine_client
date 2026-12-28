import win32gui
import img_search_utils
import serial_comm
import time
import check_hunting
from waking_from_sleep import *
from go_to_sleep import *
import copy
import logging
from itertools import count
from log_context import set_context, clear_context
import button_func

ERR_MSG = 0
STATUS_MSG = 1

# 프로그램 실행 중 캐릭터별 작업 ID (재시작하면 1부터 시작)
_run_counter = count(1)

def mainLoop(sio, btn_func, func_data, id_handle, btn_name):
  try:
    for character_name, handle in id_handle:
      run_id = next(_run_counter)
      set_context(run_id, character_name, handle, btn_name)

      logging.info(
        "run=%s char=%s handle=%s routine=%s event=START",
        run_id, character_name, handle, btn_name
      )

      result = "UNKNOWN"
      history_message = ""

      try:
        if not win32gui.IsWindow(handle):
          result = "INVALID_WINDOW"
          history_message = "윈도우 없음"
          print("핸들 없음", handle)
          sio.emit("logEvent", [history_message, character_name, ERR_MSG])
          continue

        sio.emit("logEvent", [f"{btn_name} 시작", character_name, STATUS_MSG])

        # 윈도우 앞으로 가져오기
        success, message = img_search_utils.getWindow(handle)
        if not success:
          result = "WINDOW_ACTIVATION_FAILED"
          history_message = str(message)
          sio.emit("logEvent", [message, character_name, ERR_MSG])
          continue

        # 절전 해제 및 사망 체크
        if btn_name != "status_check_button":
          success, message = waking_from_sleep_and_deathChk(sleep_time=2)
          if not success:
            result = "WAKE_FAILED"
            history_message = str(message)
            sio.emit("logEvent", [message, character_name, ERR_MSG])
            continue

        # 버튼 루틴 실행
        success, data = btn_func(
          sio, func_data, btn_name, character_name, handle
        )

        # 루틴 실패
        if not success:
          result = "ROUTINE_FAILED"
          history_message = str(data["message"])
          sio.emit("logEvent", [data["message"], character_name, ERR_MSG])
          continue

        # 절전 모드 및 성공 이후의 처리
        action = data["action"]
        message = data["message"]
        history_message = str(message)

        if action == "sleep":
          sleep_success, hunting_status = go_to_sleep_and_huntingChk(
            btn_name, character_name, sio
          )
        
          if not sleep_success:
            result = "SLEEP_FAILED"
            history_message = str(hunting_status)
            continue
          
          if hunting_status == "rest" and btn_name not in ("라탄", "부케릭", "본케릭", "부임무"):
            # 절전 해제 및 사망 체크
            success, message = waking_from_sleep_and_deathChk(sleep_time=2)
            if not success:
              result = "WAKE_FAILED"
              history_message = str(message)
              sio.emit("logEvent", [message, character_name, ERR_MSG])
              continue
            
            # 일반 사냥 복구
            success, recovery_data = button_func.normalHunting(
              sio, func_data, btn_name, character_name, handle
            )
        
            if not success:
              result = "ROUTINE_FAILED"
              history_message = str(recovery_data["message"])
              sio.emit("logEvent", [recovery_data["message"], character_name, ERR_MSG])
              continue
            
            # 다시 절전모드 진입
            sleep_success, hunting_status = go_to_sleep_and_huntingChk(
              btn_name, character_name, sio
            )
        
            if not sleep_success:
              result = "SLEEP_FAILED"
              history_message = str(hunting_status)
              continue
            
            if hunting_status != "hunting":
              result = "ROUTINE_FAILED"
              history_message = "사냥 복구 실패"
              sio.emit("logEvent", ["사냥 복구 실패", character_name, ERR_MSG])
              continue
            
          result = "SUCCESS"
          history_message = f"{btn_name}, {hunting_status} 완료"
        elif action == "status":
          sio.emit("logEvent", [f"{message} 완료", character_name, STATUS_MSG])
          result = "SUCCESS"

        elif action == "skip":
          result = "SKIPPED"

        else:
          raise ValueError(f"알 수 없는 루틴 처리 방식: {action}")

      except Exception as e:
        result = "EXCEPTION"
        history_message = str(e)
        logging.exception(
          "run=%s char=%s routine=%s event=ERROR",
          run_id, character_name, btn_name
        )
        sio.emit("logEvent", [f"루틴 실행 오류: {e}", character_name, ERR_MSG])
        continue

      finally:
        # 실패 또는 예외 발생 시 화면 캡처
        if result in (
          "WINDOW_ACTIVATION_FAILED",
          "WAKE_FAILED",
          "ROUTINE_FAILED",
          "SLEEP_FAILED",
          "EXCEPTION"
        ):
          img_search_utils.capture_failure(character_name, run_id)

        try:
          sio.emit("execution_result", {
            "button_name": btn_name,
            "character_name": str(character_name),
            "result": result,
            "message": history_message
          })
        except Exception:
          logging.exception("실행 이력 전송 실패: %s / %s", btn_name, character_name)

        logging.info("run=%s event=END result=%s", run_id, result)
        clear_context()

  finally:
    sio.emit("task_finished", btn_name)