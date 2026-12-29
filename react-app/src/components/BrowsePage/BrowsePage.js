import './BrowsePage.css'
import { useSelector, useDispatch } from 'react-redux';
import { useState, useEffect } from 'react';
import * as animeActions from "../../store/anime";
import { useHistory } from 'react-router-dom';
import * as animeStatusActions from '../../store/animestatus'


const CURRENT_YEAR = new Date().getFullYear()
const OLDEST_YEAR = 1990
// Starts at next year so that upcoming shows can be found
const YEARS = Array.from({ length: CURRENT_YEAR + 2 - OLDEST_YEAR }, (_, i) => CURRENT_YEAR + 1 - i)

const BrowsePage = () => {
    const dispatch = useDispatch();
    const history = useHistory();
    const foundAnimes = useSelector((state) => state.animeReducer["animes"]);

    const [showGenreDropdown, setShowGenreDropdown] = useState('none')
    const [showYearsDropdown, setShowYearsDropdown] = useState('none')
    const [showSeasonDropdown, setShowSeasonDropdown] = useState('none')

    const [title, setTitle] = useState('')
    const [searchTitle, setSearchTitle] = useState('')
    const [genre, setGenre] = useState(null)
    const [pickedYear, setPickedYear] = useState(null)
    const [season, setSeason] = useState(null)

    // Until a year is picked, show this year, or every year when searching by title
    const year = pickedYear || (title.trim() ? 'Any' : CURRENT_YEAR)

    // Wait until typing stops so we don't send a request for every letter
    useEffect(() => {
        const timer = setTimeout(() => setSearchTitle(title.trim()), 400)
        return () => clearTimeout(timer)
    }, [title])

    const searchYear = pickedYear || (searchTitle ? 'Any' : CURRENT_YEAR)

    useEffect(() => {
        const filters = {}
        if (searchTitle) filters.title = searchTitle
        if (genre) filters.genre = genre
        if (searchYear !== 'Any') filters.year = searchYear
        if (season) filters.season = season
        dispatch(animeActions.getAllAnime(filters))
    }, [dispatch, genre, searchTitle, searchYear, season])

    useEffect(() => {
        dispatch(animeStatusActions.resetAnimeStatus())
    }, [dispatch])

    const seasonFormat = (season) => {
        if (season === 'FALL') {
            return 'Fall'
        } else if (season === 'WINTER') {
            return 'Winter'
        } else if (season === 'SPRING') {
            return 'Spring'
        } else if (season === 'SUMMER') {
            return 'Summer'
        }
    }

    return (
        <>
            <div className='background'>
                <div className='container'>
                    <div className='filters-wrapper'>
                        <div className='filters-container'>
                            <div>
                                <div className='filter-select-title'>Search</div>
                                <div className='filter-select-search'>
                                    <i className="fas fa-search"></i>
                                    <input className='search-input' value={title} onChange={(e) => setTitle(e.target.value)}></input>
                                </div>
                            </div>

                            <div>
                                <div className='filter-select-title'>Genres</div>
                                <div className='filter-select'>
                                    {genre ? genre : 'Any'}
                                    <div>

                                        <i className="fas fa-chevron-down" onClick={(e) => setShowGenreDropdown(showGenreDropdown === 'block' ? 'none' : 'block')}></i>
                                        <ul className='genres-dropdown-container' style={{ display: showGenreDropdown === 'block' ? 'block' : 'none' }}>
                                            <li className='genres-dropdown-select' key='any' onClick={() => {
                                                setGenre(null)
                                                setShowGenreDropdown('none')
                                            }}>
                                                Any
                                            </li>
                                            <li className='genres-dropdown-select' key='action' onClick={() => {
                                                setGenre('Action')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Action
                                            </li>
                                            <li className='genres-dropdown-select' key='adventure' onClick={() => {
                                                setGenre('Adventure')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Adventure
                                            </li>
                                            <li className='genres-dropdown-select' key='comedy' onClick={() => {
                                                setGenre('Comedy')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Comedy
                                            </li>
                                            <li className='genres-dropdown-select' key='drama' onClick={() => {
                                                setGenre('Drama')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Drama
                                            </li>
                                            <li className='genres-dropdown-select' key='fantasy' onClick={() => {
                                                setGenre('Fantasy')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Fantasy
                                            </li>
                                            <li className='genres-dropdown-select' key='horror' onClick={() => {
                                                setGenre('Horror')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Horror
                                            </li>
                                            <li className='genres-dropdown-select' key='mecha' onClick={() => {
                                                setGenre('Mecha')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Mecha
                                            </li>
                                            <li className='genres-dropdown-select' key='music' onClick={() => {
                                                setGenre('Music')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Music
                                            </li>
                                            <li className='genres-dropdown-select' key='mystery' onClick={() => {
                                                setGenre('Mystery')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Mystery
                                            </li>
                                            <li className='genres-dropdown-select' key='romance' onClick={() => {
                                                setGenre('Romance')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Romance
                                            </li>
                                            <li className='genres-dropdown-select' key='sci-fi' onClick={() => {
                                                setGenre('Sci-Fi')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Sci-Fi
                                            </li>
                                            <li className='genres-dropdown-select' key='slice-of-life' onClick={() => {
                                                setGenre('Slice of Life')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Slice of Life
                                            </li>
                                            <li className='genres-dropdown-select' key='sports' onClick={() => {
                                                setGenre('Sports')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Sports
                                            </li>
                                            <li className='genres-dropdown-select' key='supernatural' onClick={() => {
                                                setGenre('Supernatural')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Supernatural
                                            </li>
                                            <li className='genres-dropdown-select' key='thriller' onClick={() => {
                                                setGenre('Thriller')
                                                setShowGenreDropdown('none')
                                            }}>
                                                Thriller
                                            </li>
                                        </ul>
                                    </div>

                                </div>

                            </div>

                            <div>
                                <div className='filter-select-title'>Year</div>
                                <div className='filter-select season'>
                                    {year}
                                    <div>
                                        <i className="fas fa-chevron-down" onClick={(e) => setShowYearsDropdown(showYearsDropdown === 'block' ? 'none' : 'block')}></i>
                                        <ul className='years-dropdown-container' style={{ display: showYearsDropdown === 'block' ? 'block' : 'none' }}>

                                            {['Any', ...YEARS].map(option => (
                                                <li className='years-dropdown-select' key={option} onClick={() => {
                                                    setPickedYear(option)
                                                    setShowYearsDropdown('none')
                                                }}>
                                                    {option}
                                                </li>
                                            ))}
                                        </ul>
                                    </div>

                                </div>

                            </div>

                            <div>
                                <div className='filter-select-title'>Season</div>
                                <div className='filter-select'>
                                    {season ? seasonFormat(season) : 'Any'}
                                    <div>
                                        <i className="fas fa-chevron-down" onClick={(e) => setShowSeasonDropdown(showSeasonDropdown === 'block' ? 'none' : 'block')}></i>
                                        <ul className='season-filter-dropdown-container' style={{ display: showSeasonDropdown === 'block' ? 'block' : 'none' }}>

                                            <li className='season-filter-dropdown-select' key='any' onClick={() => {
                                                setSeason(null)
                                                setShowSeasonDropdown('none')
                                            }}>
                                                Any
                                            </li>
                                            <li className='season-filter-dropdown-select' key='winter' onClick={() => {
                                                setSeason('WINTER')
                                                setShowSeasonDropdown('none')
                                            }}>
                                                Winter
                                            </li>

                                            <li className='season-filter-dropdown-select' key='spring' onClick={() => {
                                                setSeason('SPRING')
                                                setShowSeasonDropdown('none')
                                            }}>
                                                Spring
                                            </li>

                                            <li className='season-filter-dropdown-select' key='summer' onClick={() => {
                                                setSeason('SUMMER')
                                                setShowSeasonDropdown('none')
                                            }}>
                                                Summer
                                            </li>

                                            <li className='season-filter-dropdown-select' key='fall' onClick={() => {
                                                setSeason('FALL')
                                                setShowSeasonDropdown('none')
                                            }}>
                                                Fall
                                            </li>

                                        </ul>
                                    </div>
                                </div>
                            </div>


                        </div>
                    </div>
                    <div className='anime-container'>
                        {foundAnimes && foundAnimes.map(anime =>
                        (
                            <div className='anime-card-holder' key={anime.id} onClick={() => history.push(`/anime/${anime.id}`)}>
                                <div className='anime-card'
                                    style={{
                                        'backgroundImage': `url(${anime.extraLargePic})`
                                    }}>

                                </div>
                                <div className='anime-card-name'>
                                    {anime.title}
                                </div>
                            </div>
                        ))}


                    </div>
                </div>
            </div>

        </>
    )
}

export default BrowsePage;