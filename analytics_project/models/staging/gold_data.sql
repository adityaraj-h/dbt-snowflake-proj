with source as (

    select * from {{ source('raw', 'GOLD_DATA') }}

),

renamed as (

    select
        Date                                    as date_traded,
        Open                                 as open_value,
        High                               as day_high,
        Low                                   as day_low,
        Close                               as close_value,
        Volume                              as location
    from source

)

select * from renamed