// html이 화면에 다 실행됐을 때 실행되는 이벤트
document.addEventListener("DOMContentLoaded", () => { 
    fetch("/api/data")
        .then((response) => response.json())
        .then((data) => {
            document.getElementById("result").textContent = data.message;
        })
        .catch((error) => {
            document.getElementById("result").textContent = "데이터 불러오기 실패";
            console.error(error);
        });
});