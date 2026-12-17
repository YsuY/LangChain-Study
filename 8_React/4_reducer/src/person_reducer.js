export default function personReducer(person, action) {
    switch(action.type) {
        // 들어온 액션이 added라면
        case "added": {
            const {name, title} = action
            return {
                ...person,
                mentors: [...person.mentors, {name, title}]
            }
        }

       case "updated": {
            const { prev, next } = action
            return {
                ...person,
                mentors: person.mentors.map((mentor) => {
                    if(mentor.name === prev) {
                        return { ...mentor, name: next }
                    }
                    return mentor
                })
            }
        }
        
        case "updated": {
            const {prev, next} = action
            return {
                ...person,
                mentors: person.mentors.map((mentor) => {
                    if(mentor.name === prev) {
                        return {...mentor, name: next}
                    }
                    return mentor
                })
            }
        }

        case "deleted": {
            const {name} = action
            return {
                ...person,
                //이름이 삭제하려는 이름과 같지 않은 멘토들만 필터링해서 남김
                mentors: person.mentors.filter((mentor) => mentor.name !== name)
            } 
        }


        default: {
            throw Error(`알 수 없는 액션 타입: ${action.type}`)
        }
    }
}