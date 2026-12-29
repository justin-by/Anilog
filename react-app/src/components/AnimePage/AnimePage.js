import ReviewsContent from '../ReviewsContent/ReviewsContent';
import AnimeOverview from '../AddAnimeModal/AnimeOverview/AnimeOverview';
import './AnimePage.css'

import { useSelector, useDispatch } from 'react-redux';
import { useParams } from 'react-router';
import { useEffect, useState } from 'react';
import * as animeActions from '../../store/anime'
import * as animeStatusActions from '../../store/animestatus'
import AddAnimeModal from '../AddAnimeModal/AddAnimeModal';
import { Modal } from '../../context/Modal';
import NotFoundPage from '../404/404';



const AnimePage = () => {
    const sessionUser = useSelector((state) => state.session.user);
    const foundAnime = useSelector((state) => state.animeReducer["anime"])
    const loading = useSelector((state) => state.animeReducer["loading"])
    const foundStatus = useSelector((state) => state.animeStatusReducer["status"])
    const dispatch = useDispatch();

    const { animeId } = useParams();

    const [showDropdown, setShowDropdown] = useState('none')
    const [showModal, setShowModal] = useState(false);
    const [showTab, setShowTab] = useState('overview')
    const [status, setStatus] = useState(foundStatus)

    const capitalize = (string) => {
        const lower = string.toLowerCase();
        const first = lower.charAt(0)
        const upper = first.toUpperCase();
        const remain = lower.slice(1)
        const final = upper + remain
        return final
    }

    const onClose = () => {
        setShowModal(false);
    };

    useEffect(() => {
        dispatch(animeActions.getAnime(animeId))
    }, [dispatch, animeId])

    useEffect(() => {
        dispatch(animeStatusActions.getAnimeStatus(animeId))
        setStatus(foundStatus)
    }, [dispatch, foundStatus, animeId])




    if (loading) {
        return <div className='background-home' />
    }

    return foundAnime ? (
        <>
            <div className='anime-banner' style={{
                background: foundAnime.bannerPic ? `url(${foundAnime.bannerPic})` : (foundAnime.averageColor || 'rgb(21,31,46)')
            }}>
                <div className='anime-banner-shadow' />
            </div>
            <div className='anime-desc-background'>
                <div className='anime-desc-container'>
                    <div className='anime-picture'>
                        <img src={foundAnime.extraLargePic} alt='large anime cover' className='cover' />
                        <div className='anime-page-status'>
                            {sessionUser ? (
                                <span className='anime-status-button'>{status ? capitalize(status) : (
                                    <span onClick={() =>
                                        setShowModal(true)
                                    }>Add to List</span>
                                )}</span>
                            ) : <span>Sign in for more</span>}

                            {sessionUser && status && (
                                <i className="fas fa-chevron-down" onClick={(e) => setShowDropdown(showDropdown === 'block' ? 'none' : 'block')}></i>
                            )}

                        </div>
                        <ul className='status-dropdown-container' style={{ display: showDropdown === 'block' ? 'block' : 'none' }}>
                            <li className='status-dropdown-select' onClick={() => {
                                dispatch(animeStatusActions.updateAnimeStatus(animeId, 'WATCHED', { status: "WATCHED" }))
                                setShowDropdown('none')
                            }}>
                                Set as Complete
                            </li>
                            <li className='status-dropdown-select' onClick={() => {
                                dispatch(animeStatusActions.updateAnimeStatus(animeId, 'WATCHING', { status: "WATCHING" }))
                                setShowDropdown('none')
                            }}>
                                Set as Watching
                            </li>
                            <li className='status-dropdown-select' onClick={() => {
                                dispatch(animeStatusActions.updateAnimeStatus(animeId, 'PLANNING', { status: "PLANNING" }))
                                setShowDropdown('none')
                            }}>
                                Set as Planning
                            </li>
                        </ul>
                    </div>
                    <div className='anime-desc'>
                        <div className='anime-desc-title'>
                            <span>{foundAnime.title}</span>
                        </div>
                        <div className='anime-desc-content'>
                            <p dangerouslySetInnerHTML={{ __html: foundAnime.desc || 'No description yet.' }}></p>
                        </div>
                        <div className='anime-nav-links'>
                            <div className='anime-nav-link' onClick={() => setShowTab('overview')}>
                                Overview
                            </div>
                            <div className='anime-nav-link' onClick={() => setShowTab('reviews')}>
                                Reviews
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div className='background3'>
                <div className='container3'>
                    <div className='anime-side-info'>
                        {foundAnime.ranking && (
                            <div className='anime-rating-holder'>
                                <span className='anime-info-text-rating'><i className="fas fa-star"></i> #{foundAnime.ranking} Highest Rated All Time</span>
                            </div>
                        )}
                        <div className='anime-info-box'>
                            <div className='anime-info-section'>
                                <span className='anime-info-text'>Episodes</span>
                                <span className='anime-info-text'>{foundAnime.episodes || 'TBA'}</span>
                            </div>
                            <div className='anime-info-section'>
                                <span className='anime-info-text'>Season</span>
                                <span className='anime-info-text'>{foundAnime.season || 'TBA'}</span>
                            </div>
                            <div className='anime-info-section'>
                                <span className='anime-info-text'>Year</span>
                                <span className='anime-info-text'>{foundAnime.year || 'TBA'}</span>
                            </div>
                            <div className='anime-info-section'>
                                <span className='anime-info-text'>Synonyms</span>
                                <span className='anime-info-text'>{foundAnime.title}</span>
                                <span className='anime-info-text'>{foundAnime.japTitle}</span>
                            </div>
                            <div className='anime-info-section'>
                                <span className='anime-info-text'>Source</span>
                                <a className='anime-info-text' href={`https://anilist.co/anime/${foundAnime.id}`} target='_blank' rel='noreferrer'>AniList</a>
                            </div>
                        </div>
                    </div>
                    <div className='main-content-background'>
                        {showTab && showTab === 'reviews' ? (
                            <ReviewsContent />

                        ) : <AnimeOverview />}

                    </div>

                </div>
            </div>
            {showModal &&
                <Modal onClose={onClose}>
                    <AddAnimeModal animeId={animeId} showModal={showModal} setShowModal={setShowModal} />
                </Modal>
            }
        </>
    ) : <NotFoundPage/>

}

export default AnimePage;