// Define Action Types
const SET_ANIME = 'anime/SET_ANIME'


// Define Action Creators
const setAnime = (anime) => ({
    type: SET_ANIME,
    payload: anime
});




// Answers can arrive out of order, so only the newest request is used
let newestRequest = 0

// Define Thunks
export const getAnime = (animeId) => async (dispatch) => {
    const request = ++newestRequest
    dispatch(setAnime({ loading: true }))
    const res = await fetch(`/api/anime/${animeId}`)
    if (request !== newestRequest) return

    if (res.ok) {
        const anime = await res.json();
        dispatch(setAnime(anime))
    } else {
        dispatch(setAnime({}))
    }
}

export const getAllAnime = (filterObj) => async (dispatch) => {
    const request = ++newestRequest
    const res = await fetch(`/api/anime`, {
        method: "PATCH",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(filterObj)
    })
    if (request !== newestRequest) return

    if (res.ok) {
        const anime = await res.json();
        dispatch(setAnime(anime))
    }
}


const initialState = {};

// Define a reducer
const animeReducer = (state = initialState, action) => {
    let newState
    switch (action.type) {
        case SET_ANIME:
            newState = action.payload;
            return newState;
        default:
            return state;
    }
};


// export the reducer
export default animeReducer;